# 驱动 COMSOL MCP 建模工作流

本工作流对应「二维瞬态移动高斯激光加热 + eta 与 k(T) 协同反演」基准模型。当前阶段只准备模型与脚本；在收到用户明确指令【开始仿真】前，不向 COMSOL 同步模型。

## 模型目标

- 几何：二维矩形金属薄板截面，`Lx = 10 mm`，`Ly = 2 mm`。
- 物理：Heat Transfer in Solids，瞬态，不自动求解。
- 材料：`rho = 7800 kg/m^3`，`Cp = 500 J/(kg*K)`，`k(T)=k0*(1+beta_k*(T-T0))`。
- 热源：上表面移动高斯激光热通量 `q_laser = eta*2*P_laser/(pi*r0^2)*exp(-2*((x-x_c)^2)/(r0^2))`。
- 扫描：`x_c=x_start+v_scan*t`，`x_start=1 mm`，`v_scan=5 mm/s`，`t_end=1.6 s`。
- 边界：上表面激光 + 对流，其余边界对流；`h_conv=10 W/(m^2*K)`，`Tamb=293.15 K`。
- 研究：Time Dependent，输出时间 `range(0,0.01,t_end)`；只配置，不运行。

## MCP 同步规则

- 只有收到完全匹配的用户指令【开始仿真】后，才调用 COMSOL MCP。
- 同步时只允许调用：`comsol_start`、`laser_benchmark_create`、`model_inspect`、`geometry_get_boundaries`、`model_save`。
- 禁止调用：`study_solve`、`study_solve_async`、`study_wait`、任何会触发 Compute 的脚本。
- 同步后由用户在 COMSOL GUI 中检查边界编号并手动点击 Compute。

## 手动求解后数据流程

1. 在 COMSOL 中手动求解。
2. 导出全场温度数据为 `exports/comsol_full_temperature_field.csv`，字段为 `x,y,t,T`。
3. 导出或整理稀疏表面 clean 数据，字段为 `sensor_id,x,y,t,T_clean`。
4. 运行 `scripts/generate_sparse_surface_noise.py` 生成 0.5 K、1.0 K、2.0 K 噪声版本。
5. 运行 `scripts/validate_comsol_exports.py` 检查字段、测点数和时间范围。

## 边界编号复核

`laser_benchmark_create` 默认假设上表面边界编号为 `4`，其余边界为 `[1,2,3]`。同步后必须用 `geometry_get_boundaries` 或 COMSOL GUI 复核；如果上表面编号不同，应重新调用 `laser_benchmark_create(top_boundary=正确编号, other_boundaries=[其余编号])`。
