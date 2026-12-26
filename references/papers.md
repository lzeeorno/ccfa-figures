# 六篇会议论文的图表组织方式

选择与首批素材中的图像恢复、多模态融合、医学分割、3D 检测和驾驶规划对应的论文。会议链接指向 CVF，表号与实验细节按所链全文记录。仓库链接用于追溯实现。这组调研与用户截图的来源标注独立。

## [MambaIRv2 · CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Guo_MambaIRv2_Attentive_State_Space_Restoration_CVPR_2025_paper.pdf)　[全文](https://arxiv.org/pdf/2411.15269)　[代码](https://github.com/csguoh/MambaIR)

恢复像素需要双向上下文，单向扫描看不到后续位置，增加扫描方向又会重复计算。作者用注意式状态空间方程引入未扫描信息，按语义重排远处相似像素。图 1 在相同图像上对照查询点的感受范围，图 3 把整体网络和 ASSM、ASE、SGN 放在一起。

轻量超分用 DIV2K，经典超分用 DF2K。表 3、4 把倍率、参数与计算成本放在方法侧，Set5、Set14、B100、Urban100、Manga109 各占一组 PSNR / SSIM。表 1 先在 DIV2K 训练 250K 次的消融设置下用开关区分 MHSA、ASE、SGN，保留两个有代表性的测试集。表 2 改注入位置，表 6、7 再看 JPEG 伪影去除与去噪。检索时区分组件贡献、实现选择和任务迁移。

## [TTDG-MGM · CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Lv_Test-Time_Domain_Generalization_via_Universe_Learning_A_Multi-Graph_Matching_Approach_CVPR_2025_paper.pdf)　[全文](https://arxiv.org/pdf/2503.13012)　[代码](https://github.com/Yore0/TTDG-MGM)

无标注测试域有分布偏移，成对图匹配难维持跨域一致性。可学习的公共节点嵌入汇集形态先验，多源训练后在测试时无监督适应。图 1 将成对匹配、经公共节点匹配和等价关系并列，图 2 区分源域训练和测试时适应。

表 1、2 分别在五个眼底站点和四个息肉站点留一测试，按站点排列表头，末列平均，三次实验报告均值和标准差。表 3 改为单源训练，用 A→B 等有方向的列名。表 4 回到眼底同一协议，移除公共嵌入或先验。表 5 将匹配方式、DSC 和时间开销并排。主任务本身是泛化时，主表与附加迁移试验须靠协议区分。

## [V2X-R · CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Huang_V2X-R_Cooperative_LiDAR-4D_Radar_Fusion_with_Denoising_Diffusion_for_3D_CVPR_2025_paper.pdf)　[全文](https://arxiv.org/pdf/2411.08402)　[代码](https://github.com/ylwhxht/V2X-R)

恶劣天气损伤 LiDAR 信号，协同感知又涉及多车、跨传感器融合。论文构建 V2X-R，并用 4D 雷达特征作为扩散条件，恢复 LiDAR 特征。图 1 用实景与点云解释互补性，方法图展开融合主路径和去噪模块。

训练、验证、测试各 8084、829、3166 帧。表 1 是传感器配置。主比较表 4 分验证与测试，重复 IoU 0.3、0.5、0.7 三列。表 5 按天气，表 6 转到 K-Radar。表 7 在同一 AttFuse 雾天设置下逐项开启 U-Net、扩散、雷达条件，表 8 另测层数和损失权重。固定协议的组件表和超参数表用途不同。

## [RaCFormer · CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Chu_RaCFormer_Towards_High-Quality_3D_Object_Detection_via_Query-based_Radar-Camera_Fusion_CVPR_2025_paper.pdf)　[全文](https://arxiv.org/pdf/2412.12725)　[代码](https://github.com/cxmomo/RaCFormer)

雷达稀疏，图像深度不确定，把两路信息都压到 BEV 会丢掉实例细节。作者用雷达辅助深度估计、时序动态特征与环形查询，从图像和 BEV 采样。图 1 对照融合位置，图 2 标出各坐标空间和解码路径。

nuScenes 采用 24 轮训练、900 个查询。表 1、2 分验证与测试，输入、分辨率、主干、轮数在指标前，mAP 和 NDS 与五项误差方向相反。表 3 在 VoD 区分全域与行驶走廊。表 4–7 依次检验解码视图、深度与反射截面、动态建模和查询分布，表 8、9 再考察天气和传感器缺失。检索应保留正负向指标和空间分区。

## [SafeDrive · CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/papers/Kim_SafeDrive_Fine-Grained_Safety_Reasoning_for_End-to-End_Driving_in_a_Sparse_CVPR_2026_paper.pdf)　[全文](https://arxiv.org/pdf/2602.18887)　[代码](https://github.com/SPA-junghokim/SafeDrive)

整场景评分难定位哪辆车在哪一时刻有风险。ProposalNet 筛选轨迹，SWNet 为候选轨迹模拟稀疏交互，FRNet 分主体、分时刻分析碰撞和可行驶区域。图 1 用两组问题对照引出方案，图 2 沿候选轨迹串接模块。

NAVSIM 与 Bench2Drive 分别预训练 60、20 轮，再端到端微调 15 轮。表 1、2 分 PDMS 和 EPDMS，表 3 单列闭环 DS 与成功率。表 4 同时给出组件开关、分项指标及总分，表 5 交叉改变世界表示和安全评估粒度，表 6 拆解风险项。开闭环量纲不同，分表比跨列排名更清楚。

## [DCEvo · CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Liu_DCEvo_Discriminative_Cross-Dimensional_Evolutionary_Learning_for_Infrared_and_Visible_Image_CVPR_2025_paper.pdf)　[全文](https://arxiv.org/pdf/2503.17673)　[代码](https://github.com/Beate-Suy-Zhang/DCEvo)

可见光与红外图像融合的视觉质量和下游感知目标可能冲突。进化搜索调整损失组合，跨维度嵌入把下游信息反馈给融合网络。图 1 将优化过程与任务表现并列，图 2 围绕融合主干组织训练支路。

在 MSRS 预训练。表 1 在 M³FD、RoadScene、TNO、FMB 比较融合指标，表 2 用 M³FD 的 YOLOv8s 检测和 FMB 的 SegFormer-B1 分割评价迁移。前两表用粗体与下划线表示前两名，颜色另编码前后名次。表 3 对比不同训练策略，表 4 单独测跨维度嵌入。复刻前先读表注，以各列原始指标方向重算排名。

## 共同规律与差异

六篇都把方法模块和对应的实验变量联系起来。动机图优先展示受限信息、冲突位置或失败情形，框架图交代计算路径，实验表交代比较条件。超分按倍率和数据集展开，分割按站点和迁移方向，检测按模态和阈值，规划按评测协议。数据集数量本身不能决定表的用途。对照算法回答主结果，固定其余项改变模块回答消融，改变任务、训练域或宿主模型才支持相应的迁移结论。图表编号、颜色和数字精度随论文而变。
