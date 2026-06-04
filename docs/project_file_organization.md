# PINN-Laser-Matter-Interaction 文件整理说明

本文档记录当前项目整理后的文件结构、保留内容与已清理内容。

## 1. 当前核心目录

```text
PINN-Laser-Matter-Interaction/
  COMSOL_Multiphysics_MCP/
  docs/
  scripts/
  .gitignore
```

## 2. 保留的 4 个 COMSOL 模型版本

模型统一保留在：

```text
COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/
```

保留版本：

1. `laser_lpbf_2d_standard_eta_kT_clean.mph`
2. `laser_lpbf_2d_standard_eta_kT_v2_data_ready.mph`
3. `laser_lpbf_2d_standard_eta_kT_v3_data_ready_optimized.mph`
4. `laser_lpbf_2d_standard_eta_kT_v4_completed.mph`

其中 `v4_completed` 是当前模块 1 的最终推荐版本。

## 3. 保留的数据导出

同一模型目录下保留：

- `exports_v3/`：用于 PINN 训练、验证、噪声观测与全场数据的主要数据集。
- `exports_v4/`：用于网格无关性、时间步无关性、底边界敏感性和 constant-k baseline 检查的数据集。

这些数据直接服务于模块 2 和模块 3，因此暂不删除。

## 4. 保留的脚本

`scripts/` 中保留模型构建、优化、后处理和验证脚本。

这些脚本用于复现实验流程，不属于临时垃圾文件。

## 5. 保留的文档

`docs/` 中保留模块 1 评审、COMSOL MCP 使用说明与模型说明文档。

其中：

- `m1_v4_completed_review.md` 是模块 1 当前最重要的评审文件。
- `project_file_organization.md` 是本次整理记录。

## 6. 已清理内容

本次整理已清理或不再保留以下内容：

- `module1_forward_simulation_package/`：此前生成的汇总副本，内容与原始模型、导出、脚本和文档重复。
- `COMSOL_Multiphysics_MCP/comsol_models/laser_transient_eta_kT_benchmark/`：早期非主线 benchmark 模型目录。
- `COMSOL_Multiphysics_MCP/comsol_models/laser_lpbf_2d_standard_eta_kT/exports/`：空导出目录。
- 源码目录中的 `__pycache__/` 缓存。

## 7. 暂不删除内容

暂不删除：

- `COMSOL_Multiphysics_MCP/.venv/`

原因：该目录是本地 COMSOL MCP/Python 运行环境。虽然体积较大，但删除后需要重新安装环境，可能影响后续复现与模型操作。该目录已加入 `.gitignore`，不会进入版本控制。
