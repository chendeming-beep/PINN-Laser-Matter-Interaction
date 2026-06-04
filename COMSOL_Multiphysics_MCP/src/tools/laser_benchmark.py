"""Project-specific laser heating benchmark tools.

These tools create COMSOL models but deliberately do not run studies.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .session import session_manager


MODEL_NAME = "laser_transient_eta_kT_benchmark"


def _safe_step(warnings: list[str], label: str, func):
    try:
        return func()
    except Exception as exc:  # COMSOL feature/property names vary by version.
        warnings.append(f"{label}: {exc}")
        return None


def register_laser_benchmark_tools(mcp: FastMCP) -> None:
    """Register the laser heating benchmark builder."""

    @mcp.tool()
    def laser_benchmark_create(
        save_model: bool = True,
        model_name: str = MODEL_NAME,
        file_path: Optional[str] = None,
        top_boundary: int = 4,
        other_boundaries: list[int] | None = None,
        allow_pde_fallback: bool = False,
    ) -> dict:
        """
        Create the 2D transient moving Gaussian laser heating benchmark.

        This configures geometry, parameters, k(T), heat-transfer physics, mesh,
        time-dependent study, and export placeholders. It never runs the solver.

        Args:
            save_model: Save the model after creation.
            model_name: COMSOL model name.
            file_path: Optional .mph output path.
            top_boundary: Boundary number for y=Ly laser surface; verify in GUI.
            other_boundaries: Remaining convective boundaries; defaults to [1,2,3].
            allow_pde_fallback: If True, use core CoefficientFormPDE when HeatTransfer fails.

        Returns:
            Summary of configured nodes and any version-specific warnings.
        """
        if not session_manager.is_connected:
            return {"success": False, "error": "No active COMSOL session. Start with comsol_start first."}

        client = session_manager.client
        if client is None:
            return {"success": False, "error": "Client not available."}

        warnings: list[str] = []
        other_boundaries = other_boundaries or [1, 2, 3]

        try:
            model = client.create(model_name)
            session_manager.add_model(model)
            session_manager.set_current_model(model.name())
            jm = model.java

            # Global parameters use SI units unless explicitly marked.
            params = jm.param()
            parameter_values = {
                "Lx": ("10[mm]", "Plate length"),
                "Ly": ("2[mm]", "Plate thickness"),
                "T0": ("293.15[K]", "Initial temperature"),
                "Tamb": ("293.15[K]", "Ambient temperature"),
                "rho": ("7800[kg/m^3]", "Density"),
                "Cp": ("500[J/(kg*K)]", "Heat capacity"),
                "k0": ("25[W/(m*K)]", "Reference thermal conductivity"),
                "beta_k": ("8e-4[1/K]", "Temperature coefficient of thermal conductivity"),
                "eta": ("0.35", "Laser absorptivity"),
                "P_laser": ("200[W]", "Laser power"),
                "r0": ("0.4[mm]", "Laser spot radius"),
                "x_start": ("1[mm]", "Laser start position"),
                "v_scan": ("5[mm/s]", "Laser scan speed"),
                "t_end": ("1.6[s]", "End time"),
                "h_conv": ("10[W/(m^2*K)]", "Convective heat transfer coefficient"),
                "k_T": ("k0*(1+beta_k*(T-T0))", "Temperature-dependent thermal conductivity"),
                "x_c": ("x_start+v_scan*t", "Moving laser center"),
                "q_laser": ("eta*2*P_laser/(pi*r0^2)*exp(-2*((x-x_c)^2)/(r0^2))", "Moving Gaussian laser heat flux"),
            }
            for name, (value, desc) in parameter_values.items():
                params.set(name, value, desc)

            comp = jm.component().create("comp1", True)
            geom = comp.geom().create("geom1", 2)
            rect = geom.feature().create("r1", "Rectangle")
            rect.set("size", ["Lx", "Ly"])
            rect.set("pos", ["0", "0"])
            rect.label("2D metal plate cross-section")
            geom.run()

            mat = comp.material().create("mat1", "Common")
            mat.label("Equivalent metal with k(T)")
            pg = mat.propertyGroup("def")
            _safe_step(warnings, "set density", lambda: pg.set("density", "rho"))
            _safe_step(warnings, "set heat capacity", lambda: pg.set("heatcapacity", "Cp"))
            _safe_step(warnings, "set thermal conductivity", lambda: pg.set("thermalconductivity", "k_T"))

            physics_tag = "ht"
            try:
                ht = comp.physics().create("ht", "HeatTransfer", "geom1")
                ht.label("Transient heat transfer with moving Gaussian laser")
                _safe_step(warnings, "set initial temperature", lambda: ht.feature("init1").set("Tinit", "T0"))

                laser = _safe_step(warnings, "create laser heat flux", lambda: ht.create("hf_laser", "HeatFluxBoundary", 1))
                if laser is not None:
                    laser.label("Moving Gaussian laser heat flux")
                    _safe_step(warnings, "select laser boundary", lambda: laser.selection().set([top_boundary]))
                    _safe_step(warnings, "set laser heat flux", lambda: laser.set("q0", "q_laser"))

                conv_top = _safe_step(warnings, "create top convection", lambda: ht.create("conv_top", "ConvectiveHeatFlux", 1))
                if conv_top is not None:
                    conv_top.label("Top surface convection")
                    _safe_step(warnings, "select top convection boundary", lambda: conv_top.selection().set([top_boundary]))
                    _safe_step(warnings, "set top convection h", lambda: conv_top.set("h", "h_conv"))
                    _safe_step(warnings, "set top convection ambient", lambda: conv_top.set("Text", "Tamb"))

                conv_rest = _safe_step(warnings, "create remaining convection", lambda: ht.create("conv_rest", "ConvectiveHeatFlux", 1))
                if conv_rest is not None:
                    conv_rest.label("Remaining boundary convection")
                    _safe_step(warnings, "select remaining boundaries", lambda: conv_rest.selection().set(other_boundaries))
                    _safe_step(warnings, "set remaining convection h", lambda: conv_rest.set("h", "h_conv"))
                    _safe_step(warnings, "set remaining convection ambient", lambda: conv_rest.set("Text", "Tamb"))
            except Exception as exc:
                if not allow_pde_fallback:
                    raise RuntimeError(
                        "HeatTransfer interface failed to initialize. "
                        "Enable/check the Heat Transfer Module license and restart COMSOL/Codex, "
                        "or set allow_pde_fallback=True for a core PDE model."
                    ) from exc
                warnings.append(
                    "HeatTransfer interface unavailable; falling back to CoefficientFormPDE "
                    f"from COMSOL core: {exc}"
                )
                physics_tag = "c"
                pde = comp.physics().create("c", "CoefficientFormPDE", "geom1")
                pde.label("Core PDE approximation of transient heat conduction")
                _safe_step(warnings, "set PDE field name", lambda: pde.field("dimensionless").field("T"))
                _safe_step(warnings, "set PDE component", lambda: pde.field("dimensionless").component(["T"]))
                cfeq = _safe_step(warnings, "get coefficient form equation", lambda: pde.feature("cfeq1"))
                if cfeq is not None:
                    _safe_step(warnings, "set PDE mass coefficient da", lambda: cfeq.set("da", "rho*Cp"))
                    _safe_step(warnings, "set PDE diffusion coefficient c", lambda: cfeq.set("c", "k_T"))
                    _safe_step(warnings, "set PDE source f", lambda: cfeq.set("f", "0"))
                init = _safe_step(warnings, "create PDE initial value", lambda: pde.create("initT", "init", 2))
                if init is not None:
                    _safe_step(warnings, "set PDE initial value", lambda: init.set("T", "T0"))
                flux = _safe_step(warnings, "create PDE laser flux boundary", lambda: pde.create("flux_laser", "FluxBoundary", 1))
                if flux is not None:
                    flux.label("Moving Gaussian laser flux plus convection term")
                    _safe_step(warnings, "select PDE laser boundary", lambda: flux.selection().set([top_boundary]))
                    _safe_step(warnings, "set PDE boundary flux", lambda: flux.set("g", "q_laser+h_conv*(Tamb-T)"))
                flux_rest = _safe_step(warnings, "create PDE convection boundary", lambda: pde.create("flux_rest", "FluxBoundary", 1))
                if flux_rest is not None:
                    flux_rest.label("Remaining convection flux")
                    _safe_step(warnings, "select PDE convection boundaries", lambda: flux_rest.selection().set(other_boundaries))
                    _safe_step(warnings, "set PDE convection flux", lambda: flux_rest.set("g", "h_conv*(Tamb-T)"))

            mesh = comp.mesh().create("mesh1", "geom1")
            size_path = lambda: mesh.feature().create("size_path", "Size")
            size = _safe_step(warnings, "create path mesh size", size_path)
            if size is not None:
                size.label("Laser path refinement target")
                _safe_step(warnings, "set custom mesh flag", lambda: size.set("custom", "on"))
                _safe_step(warnings, "set maximum mesh size", lambda: size.set("hmax", "r0/5"))
            _safe_step(warnings, "set automatic mesh level", lambda: mesh.autoMeshSize(4))
            _safe_step(warnings, "build mesh", lambda: mesh.run())

            study = jm.study().create("std1")
            study.label("Time dependent study, not solved by MCP")
            time = study.create("time", "Transient")
            _safe_step(warnings, "set output time list", lambda: time.set("tlist", "range(0,0.01,t_end)"))
            _safe_step(warnings, "activate thermal physics in study", lambda: time.set("activate", [physics_tag, "on"]))

            # Export nodes are placeholders until a solution exists.
            export = jm.result().export()
            data_full = _safe_step(warnings, "create full-field export", lambda: export.create("data_full_T", "Data"))
            if data_full is not None:
                data_full.label("Full field temperature export after manual solve")
                _safe_step(warnings, "set full export expression", lambda: data_full.set("expr", ["x", "y", "t", "T"]))
                _safe_step(warnings, "set full export filename", lambda: data_full.set("filename", "exports/comsol_full_temperature_field.csv"))

            if save_model:
                if file_path is None:
                    file_path = str(Path.cwd() / "comsol_models" / model_name / f"{model_name}.mph")
                out = Path(file_path)
                out.parent.mkdir(parents=True, exist_ok=True)
                model.save(str(out))

            return {
                "success": True,
                "model": model.name(),
                "saved_to": file_path if save_model else None,
                "solved": False,
                "top_boundary_assumption": top_boundary,
                "other_boundaries": other_boundaries,
                "physics_tag": physics_tag,
                "parameters": list(parameter_values.keys()),
                "warnings": warnings,
                "next_manual_steps": [
                    "Open/inspect the model in COMSOL.",
                    "Verify top_boundary is the y=Ly boundary before solving.",
                    "Click Compute manually in COMSOL when ready.",
                    "Export clean temperature data, then run project post-processing scripts.",
                ],
            }
        except Exception as exc:
            return {"success": False, "error": f"Failed to create laser benchmark: {exc}", "warnings": warnings}
