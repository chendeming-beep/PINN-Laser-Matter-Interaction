# 模块 0：文献矩阵与创新边界

## 0.1 模块目标

本模块的目标不是泛泛整理 PINN 或激光加工文献，而是为本项目第一篇论文锁定创新边界。

项目总方向固定为：

> 稀疏温度观测下激光瞬态热传导中吸收率与温度相关热导率的物理信息神经网络协同反演方法。

英文表述：

> Simultaneous inversion of laser absorptivity and temperature-dependent thermal conductivity in transient laser heating using physics-informed neural networks from sparse temperature observations.

模块 0 完成后，需要能清楚说明：

> 本文与二维瞬态静止/移动热源逆热传导 PINN 的区别在于：该类工作主要关注热源项或常规热物性参数的反演；而本文聚焦激光加热中吸收率 eta 与温度相关热导率 k(T) 的耦合辨识，并在稀疏表面温度观测条件下分析其病态性、鲁棒性和反演稳定性。

## 0.2 文献分类任务

后续阅读文献时，必须按以下五类归档。

| 类别 | 需要回答的问题 | 对本文的作用 |
|---|---|---|
| 热导率/热物性反演 | 是否反演 k、alpha、rhoCp？是否考虑 k(T)？是否与激光加热结合？ | 判断 k(T) 反演是否已有充分工作 |
| 激光热源参数化 | 是否使用高斯热源、移动热源、吸收率、光斑半径、扫描速度？是否反演 P、r0、v、eta？ | 判断热源反演是否能作为创新点 |
| PINN 温度场预测 | PINN 用于正问题还是逆问题？是否使用稀疏传感器数据？ | 作为方法背景，不作为主创新 |
| 多层热历史/激光增材热过程 | 是否涉及 LPBF、DED、LMD、多层热历史？ | 作为背景和未来扩展 |
| PINN 校准/参数识别 | 是否涉及损失权重、参数约束、噪声鲁棒性、数据-物理融合？ | 为方法设计提供依据 |

## 0.3 核心文献矩阵

### 精读文献

| 编号 | 年份 | 作者 | 题目 | 期刊/会议 | 研究对象 | 物理模型 | PINN 用途 | 是否为逆问题 | 反演参数 | 是否考虑 k(T) | 是否考虑 eta | 是否稀疏观测 | 是否加噪声 | 主要贡献 | 局限性 | 与本文关系 |
|---|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | 2021 | Q. Zhu, Z. Liu, J. Yan | Machine learning for metal additive manufacturing: predicting temperature and melt pool fluid dynamics using physics-informed neural networks | Computational Mechanics | 金属增材制造温度场与熔池流动 | 热传导/流动多物理场 | 温度与熔池动力学预测 | 否，主要为正问题预测 | 无 | 不作为核心 | 不作为核心 | 否 | 有一定鲁棒性讨论 | 将 PINN 引入金属 AM 热-流预测，是激光 AM-PINN 早期代表 | 重点是预测，不是热物性-吸收率反演 | 背景扩展文献 |
| R02 | 2021 | L. Zhu, Y. Zhang | Inverse modeling of thermal conductivity in laser additive manufacturing using physics-informed neural networks | Computational Mechanics | 激光增材热导率反演 | 激光热传导 | 热导率反演 | 是 | 热导率 | 主要关注热导率，需重点核查是否为常数或等效参数 | 未作为主对象 | 有限观测 | 可能涉及噪声 | 证明 PINN 可用于激光增材中的热导率逆建模 | 未系统讨论 eta 与 k(T) 的耦合辨识 | 直接支撑文献，也是潜在竞争文献 |
| R03 | 2023 | E. Hosseini 等 | Single-track thermal analysis of laser powder bed fusion process: Parametric solution through physics-informed neural networks | Computer Methods in Applied Mechanics and Engineering | LPBF 单道热分析 | 连续介质激光热传导 | 参数化温度场求解 | 主要为正问题/参数化解 | 工艺和材料参数作为输入参数 | 材料参数参与参数化 | 激光功率/扫描速度等作为参数 | 否 | 主要数值对比 | 给出 LPBF 单道热问题的快速参数化 PINN 解 | 不以 eta + k(T) 反演为目标 | 重要支撑文献 |
| R04 | 2023 | S. Liao, T. Xue, J. Jeong, S. Webster, K. Ehmann, J. Cao | Hybrid thermal modeling of additive manufacturing processes using physics-informed neural networks for temperature prediction and parameter identification | Computational Mechanics | AM 热模型 | 热传导模型与数据融合 | 温度预测与参数识别 | 是 | 未知热模型参数 | 非主线 | 可能涉及热输入相关参数 | 使用少量高质量数据 | 需要关注 | 将物理模型和少量数据融合用于温度预测与参数识别 | 参数识别较宽泛，未聚焦 eta-k(T) 耦合病态性 | 重要支撑文献 |
| R05 | 2023 | S. Li 等 | A physics-informed neural network framework to predict 3D temperature field without labeled data in process of laser metal deposition | Engineering Applications of Artificial Intelligence | LMD 3D 温度场 | 激光沉积热传导 | 无标签温度场预测 | 否 | 无 | 未作为主对象 | 未作为主对象 | 否 | 训练稳定性讨论 | 证明 PINN 可在无标签条件下预测 LMD 3D 温度场 | 正问题预测，不解决反演 | 背景扩展文献 |
| R06 | 2024 | B. Peng, A. Panesar | Multi-layer thermal simulation using physics-informed neural network | Additive Manufacturing | DED 多层热历史 | 多层瞬态热传导 | 多层热历史预测 | 否 | 无 | 非主线 | 非主线 | 否 | 未作为主线 | 将 PINN 扩展到多层 DED 热历史 | 超出第一篇二维单层/单道范围 | 背景扩展文献 |
| R07 | 2024 | J. Tang 等 | On the calibration of thermo-microstructural simulation models for Laser Powder Bed Fusion process: Integrating physics-informed neural networks with cellular automata | Additive Manufacturing | LPBF 热-微观组织模型校准 | PINN 热模型 + CA 微观组织 | 模型校准与快速反演 | 是 | Goldak 等热模型参数 | 材料参数作为模型输入 | 热源模型参数校准 | 使用实验/数值数据 | 未作为主线 | 体现 PINN 可作为高效校准器 | 关注热源模型/微观组织，不是 eta-k(T) 耦合 | 重要支撑文献 |
| R08 | 2024 | F. Jiang, M. Xia, Y. Hu | Physics-Informed Machine Learning for Accurate Prediction of Temperature and Melt Pool Dimension in Metal Additive Manufacturing | 3D Printing and Additive Manufacturing | 金属 AM 温度与熔池尺寸 | 热传导 PDE 约束 | 温度和熔池尺寸预测 | 否 | 无 | 非主线 | 非主线 | 少量标注数据 | 未作为核心 | 说明少量数据 + 物理约束可预测 AM 温度场 | 预测型工作，不做材料-吸收率协同反演 | 背景扩展文献 |
| R09 | 2024 | J. Kim 等 | Thermal conductivity estimation using Physics-Informed Neural Networks with limited data | Engineering Applications of Artificial Intelligence | 有限数据热导率估计 | 热传导方程 | 热导率估计 | 是 | 热导率 k | 通常以参数估计为主 | 否 | 是，极少数据 | 是 | 针对有限数据条件下的热导率估计 | 非激光加热；未考虑 eta-k(T) 耦合 | 重要支撑文献 |
| R10 | 2025 | P. Sajadi 等 | Two-dimensional temperature field prediction with in-situ data in metal additive manufacturing using physics-informed neural networks | Engineering Applications of Artificial Intelligence | 金属 AM 二维温度场 | 热传导约束 | 原位数据融合温度场预测 | 否/弱逆问题 | 无或非主线 | 非主线 | 非主线 | 是，原位数据 | 可能涉及 | 将原位温度数据融入 PINN 进行二维温度场预测 | 重点是预测和数据融合，不是参数协同反演 | 重要支撑文献 |
| R11 | 2025 | Y. Shang, H. Ban, D. Liu | Simultaneous identification of boundary heat flux and thermal conductivity in inverse heat conduction problems using physics-informed neural networks | Thermal Science and Engineering Progress | 逆热传导 | 一维热传导 | 热流与热导率同步识别 | 是 | 边界热流、热导率 | 涉及温度相关热导率测试 | 否 | 是，稀疏温度信号 | 是 | 证明热流与热导率可用 PINN 同步识别 | 主要是一维非激光边界热流；未处理激光吸收率与二维移动热源 | 直接竞争文献 |
| R12 | 2025 | B. Peng, A. Panesar | Multi-layer thermal history prediction framework for directed energy deposition based on extended physics-informed neural networks (XPINN) | Additive Manufacturing | DED 多层热历史 | 多层瞬态热传导 | XPINN 热历史预测 | 否 | 无 | 非主线 | 非主线 | 否 | 未作为核心 | 扩展多层 DED 热历史预测能力 | 复杂场景扩展，不是第一篇主线 | 背景扩展文献 |
| R13 | 2025 | C. Cai 等 | Physics-informed neural network for estimating surface heat flux from surface temperature measurements | International Journal of Heat and Mass Transfer | 表面热流估计 | 逆热传导 | 表面热流反演 | 是 | 表面热流 | 否 | 否 | 有限表面温度 | 是 | 使用表面温度测量估计热流 | 非激光，且不反演 k(T) 或 eta | 直接竞争文献 |
| R14 | 2026 | M. S. Bidou, J.-G. Bauzin, N. Laraqi | Physics-informed neural networks for 2D-transient inverse heat conduction problem involving static and moving heat source | International Journal of Heat and Mass Transfer | 二维瞬态静止/移动热源 IHCP | 线性二维薄板热传导 | 热物性识别与热源识别 | 是 | lambda_x、lambda_y、rhoC、热源强度/位置/宽度 | 未系统聚焦 k(T) | 否 | 是，有限测量 | 是 | 直接解决二维静止/移动热源逆热传导问题 | 与“移动热源反演”高度重合；但未聚焦激光 eta 与温度相关 k(T) 的耦合 | 最重要直接竞争文献 |
| R15 | 2026 | H. Wu, Y. Shang, D. Liu | Identification of a moving heat-flux boundary condition in thermite-based wellbore plugging and abandonment with physics-informed neural networks | International Journal of Heat and Mass Transfer | 移动边界热流反演 | 轴向移动热流 + 热传导 | 移动热流轮廓与传播速度识别 | 是 | 热流轮廓、传播速度 | 否 | 否 | 外表面温度 | 是 | 将移动热流结构嵌入 PINN 进行稳定识别 | 非激光材料问题，不涉及 eta-k(T) | 直接竞争文献 |

### 泛读文献池

| 编号 | 年份 | 题目 | 建议用途 |
|---|---:|---|---|
| E01 | 2019 | Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations | PINN 基础理论引用 |
| E02 | 2021 | Physics-informed machine learning | PIML 综述和理论背景 |
| E03 | 2022 | Multi-domain physics-informed neural network for solving forward and inverse problems of steady-state heat conduction in multilayer media | 热传导 PINN 扩展背景 |
| E04 | 2023 | Physics-informed neural networks for studying heat transfer in porous media | 热导率/有效热物性预测背景 |
| E05 | 2024 | T-phPINN: Physics-informed neural networks for solving 2D non-Fourier heat conduction equations | 激光脉冲/非傅里叶热传导背景 |
| E06 | 2024 | Detection of surface moving heat source using experimental temperature measurements on the opposite surface and inverse techniques | 传统移动热源反演参照 |
| E07 | 2024 | A systematic study of two machine learning-based approaches for solving non-linear inverse heat conduction problems in one-dimensional domains | 非线性 IHCP 与温度相关材料背景 |
| E08 | 2025 | Convolutional physics-informed neural networks for heat flux prediction under noisy data conditions | 噪声鲁棒性和热流反演背景 |
| E09 | 2025 | Physics-based data augmentation enables accurate machine learning prediction of melt pool geometry | 稀疏数据和熔池几何预测背景 |
| E10 | 2026 | Variational Physics-Informed Neural Network for 3D Transient Melt Pool Thermal Modeling | 后续 3D 熔池热模型扩展 |

## 0.4 创新边界对照表

| 研究能力/特征 | 已有工作是否覆盖 | 代表文献 | 本文是否覆盖 | 本文差异 |
|---|---|---|---|---|
| 二维瞬态热传导 | 是 | R10, R14 | 是 | 本文将二维瞬态热传导作为载体，不作为主创新 |
| 移动高斯热源 | 是 | R03, R07, R14 | 是 | 本文热源为激光加热输入，用于引出 eta 与 k(T) 耦合 |
| 热源强度反演 | 是 | R11, R13, R14, R15 | 部分 | 本文不主打抽象热源强度，而主打激光吸收率 eta |
| 热源位置反演 | 是 | R14 | 否/非主线 | 本文默认激光轨迹、速度、光斑半径已知 |
| 常数热导率反演 | 是 | R02, R09, R11, R14 | 作为对照 | 本文用常数 k 作为 baseline，证明其会导致 eta 偏差 |
| 温度相关热导率 k(T) 反演 | 部分 | R11, E07 | 是 | 本文聚焦激光局部强加热下的 k(T)，而非一般一维 IHCP |
| 激光吸收率 eta 反演 | 部分 | R07 可能涉及热源校准 | 是 | 本文将 eta 作为独立物理参数，而非泛化热源幅值 |
| eta 与 k(T) 协同反演 | 较少系统覆盖 | R02, R11, R14 均未完整覆盖 | 是 | 本文核心创新：研究 eta-k(T) 耦合辨识和病态性 |
| 稀疏表面温度观测 | 是 | R10, R11, R13, R14, R15 | 是 | 本文将其作为激光测温受限场景的核心约束 |
| 噪声鲁棒性 | 是 | R11, R13, R14, R15 | 是 | 本文分析噪声对 eta 与 k(T) 分别造成的偏差 |
| 不确定性评估 | 部分 | 部分 PINN/PIML 文献 | 可作为增强 | 第一篇可用 ensemble PINN 输出置信区间 |
| COMSOL-PINN 数值数据闭环 | 是/部分 | R15 使用 COMSOL 数值验证 | 是 | 本文用 COMSOL 构建激光加热真值，服务 eta-k(T) 协同反演 |

## 0.5 不能作为第一篇主创新的内容

以下内容只能作为背景、baseline 或实验组成，不能作为论文主卖点：

1. 单纯用 PINN 解热传导方程。
2. 单纯预测二维温度场。
3. 单纯反演移动热源位置。
4. 单纯反演热源强度。
5. 单纯做高斯热源参数识别。
6. 单纯加入测量噪声。
7. 单纯比较 PINN 和 FEM/COMSOL。

原因：

- 二维移动热源反演已有 R14 这类直接竞争工作。
- 热流与热导率同步反演已有 R11 这类相近工作。
- 温度场预测已有 R01、R03、R05、R08、R10、R12 等大量工作。

因此，本文必须坚持：

> 主创新不是“移动热源反演”，而是“激光吸收率 eta 与温度相关热导率 k(T) 的耦合辨识”。

## 0.6 Research gap 草稿

建议在 Introduction 中压缩成 3 个研究缺口。

1. 现有 PINN 激光热过程研究多关注温度场预测、熔池几何预测或热源参数校准，对激光吸收率与材料热物性之间的耦合辨识关注不足。

2. 现有热物性反演研究通常将热导率视为常数或等效参数；即使考虑温度相关热导率，也多停留在一般逆热传导问题中，未充分结合激光局部强加热下 k(T) 与热源吸收之间的耦合影响。

3. 在稀疏表面温度观测条件下，吸收率 eta 与温度相关热导率 k(T) 都会影响温升幅值和扩散速率，导致参数可辨识性下降；现有研究缺少针对该耦合病态性的系统 PINN 反演框架和鲁棒性分析。

## 0.7 Contribution 草稿

建议论文贡献固定为以下 3 条。

1. 提出一种用于二维瞬态激光加热逆问题的 PINN 协同反演框架，可同时识别激光吸收率 eta 与温度相关热导率 k(T)。

2. 构建基于 COMSOL 的二维移动高斯激光加热数值实验体系，模拟稀疏表面温度观测，并系统分析测点数量与噪声水平对反演精度的影响。

3. 通过与常数热导率假设、单参数反演和 baseline PINN 的对比，揭示忽略 k(T) 会导致吸收率 eta 反演偏差，并验证 eta-k(T) 协同反演的必要性。

## 0.8 Introduction 初稿骨架

### 第 1 段：研究背景

核心论点：

激光加工、激光增材制造和局部激光加热过程中，瞬态温度场直接影响熔池形貌、热影响区、残余应力、微观组织演化和最终成形质量。因此，准确获得温度场、热源吸收特性和材料热物性参数是激光-物质相互作用建模与工艺控制的基础。

建议引用：

- R01：PINN 用于金属 AM 温度与熔池动力学预测。
- R03：LPBF 单道热分析参数化 PINN。
- R05/R10：激光沉积或金属 AM 温度场预测。

### 第 2 段：逆问题困难

核心论点：

实际激光热过程中，吸收率 eta、热导率 k、边界换热系数 h 等参数通常难以直接测量。温度观测又往往是稀疏、带噪、局限于表面或少数测点的。尤其在局部强加热条件下，eta 与 k(T) 会同时影响温升幅值和扩散行为，使逆问题呈现强耦合和病态性。

建议引用：

- R02：激光增材热导率反演。
- R11：热流与热导率同步反演。
- R13/R14：稀疏温度观测下的 IHCP-PINN。

### 第 3 段：PINN 方法发展

核心论点：

PINN 通过在损失函数中嵌入 PDE、初始条件和边界条件，可以在少量观测数据下约束神经网络解空间，因而适合热传导正反问题。近年来，PINN 已用于 AM 温度场预测、LPBF 参数化热分析、多层热历史预测和模型校准。

建议引用：

- E01/E02：PINN/PIML 基础。
- R03/R04：参数化解和参数识别。
- R06/R07/R12：多层热历史和模型校准。

### 第 4 段：研究缺口

核心论点：

尽管已有研究覆盖了二维移动热源识别、常数热导率反演、热流-热导率同步识别和激光增材温度场预测，但尚缺少面向激光瞬态加热的 eta 与 k(T) 协同反演研究。特别是，在稀疏表面温度观测下，如何区分“吸收率变化导致的温升”和“温度相关热导率变化导致的热扩散差异”，仍缺乏系统的 PINN 建模与验证。

建议引用：

- R11：热流与热导率同步识别，但非激光二维 eta-k(T)。
- R14：二维静止/移动热源 IHCP-PINN，但未聚焦激光 eta 与 k(T)。
- R02：激光热导率反演，但未系统处理 eta-k(T) 耦合。

### 第 5 段：本文贡献

核心论点：

本文提出面向二维瞬态激光加热的 PINN 协同反演框架，以 COMSOL 生成的移动高斯激光加热温度场为数值真值，仅使用稀疏表面温度观测，同时反演激光吸收率 eta 与温度相关热导率 k(T)。通过噪声、测点数量、常数 k 假设、单参数反演和 baseline PINN 对比，系统验证协同反演的必要性和稳定性。

建议直接列出三条 contribution：

- simultaneous inversion of eta and k(T);
- COMSOL-based sparse-observation benchmark for transient laser heating;
- evidence that ignoring k(T) biases eta inversion.

## 0.9 当前最重要的竞争文献判断

### 竞争文献 1：R14

R14 已经覆盖：

- 二维瞬态热传导；
- 静止/移动热源；
- 有限温度测量；
- 材料参数识别；
- 热源幅值、位置、宽度识别；
- 噪声鲁棒性。

因此，本文不能主打：

> 我们用 PINN 解决二维移动热源反演。

本文必须主打：

> 我们研究激光加热中 eta 与 k(T) 的耦合辨识。

### 竞争文献 2：R11

R11 已经覆盖：

- 热流与热导率同步识别；
- 稀疏温度信号；
- 噪声影响；
- 温度相关热导率测试。

因此，本文不能主打：

> 我们首次同时识别热流和热导率。

本文必须主打：

> 我们将同步识别问题转化到二维瞬态激光加热场景，并把抽象热流幅值替换为具有明确物理意义的激光吸收率 eta，同时研究 eta 与 k(T) 的耦合偏差。

## 0.10 模块 0 验收清单

完成模块 0 时，需要检查以下事项：

- [ ] 至少整理 15 篇核心文献。
- [ ] 每篇文献都有“主要贡献、局限性、与本文关系”。
- [ ] R14 被单独列为最重要直接竞争文献。
- [ ] R11 被列为热流-热导率同步反演的关键竞争文献。
- [ ] 创新边界表明确指出本文不是移动热源反演重复工作。
- [ ] Research gap 控制在 3 条，不发散到 3D、熔池流动、相变、多层 AM。
- [ ] Contribution 控制在 3 条，主语都是本文确实能完成的工作。
- [ ] Introduction 骨架能自然导向 eta + k(T) 协同反演。

## 0.11 可直接用于汇报的一句话

> 已有 PINN 研究已较充分覆盖激光增材温度场预测、二维静止/移动热源反演以及常规热物性参数识别；本课题的差异在于面向二维瞬态激光加热，仅利用稀疏表面温度观测，同时反演具有明确激光物理意义的吸收率 eta 与温度相关热导率 k(T)，并分析二者耦合导致的反演病态性和鲁棒性问题。

## 0.12 参考链接

- Q. Zhu, Z. Liu, J. Yan, 2021, Computational Mechanics, DOI: https://doi.org/10.1007/s00466-020-01952-9
- L. Zhu, Y. Zhang, 2021, Computational Mechanics, DOI: https://doi.org/10.1007/s00466-021-01993-w
- E. Hosseini et al., 2023, Computer Methods in Applied Mechanics and Engineering, DOI: https://doi.org/10.1016/j.cma.2023.116019
- S. Liao et al., 2023, Computational Mechanics, DOI: https://doi.org/10.1007/s00466-022-02257-9
- S. Li et al., 2023, Engineering Applications of Artificial Intelligence, DOI: https://doi.org/10.1016/j.engappai.2023.105908
- B. Peng, A. Panesar, 2024, Additive Manufacturing, DOI: https://doi.org/10.1016/j.addma.2024.104498
- J. Tang et al., 2024, Additive Manufacturing, DOI: https://doi.org/10.1016/j.addma.2024.104574
- F. Jiang, M. Xia, Y. Hu, 2024, 3D Printing and Additive Manufacturing, DOI: https://doi.org/10.1089/3dp.2022.0363
- P. Sajadi et al., 2025, Engineering Applications of Artificial Intelligence, DOI: https://doi.org/10.1016/j.engappai.2025.110636
- B. Peng, A. Panesar, 2025, Additive Manufacturing, DOI: https://doi.org/10.1016/j.addma.2025.104953
- Y. Shang, H. Ban, D. Liu, 2025, Thermal Science and Engineering Progress, DOI: https://doi.org/10.1016/j.tsep.2025.103905
- M. S. Bidou, J.-G. Bauzin, N. Laraqi, 2026, International Journal of Heat and Mass Transfer, DOI: https://doi.org/10.1016/j.ijheatmasstransfer.2026.128349
- H. Wu, Y. Shang, D. Liu, 2026, International Journal of Heat and Mass Transfer, DOI: https://doi.org/10.1016/j.ijheatmasstransfer.2026.129004
