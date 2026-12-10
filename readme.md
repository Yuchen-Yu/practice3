# Superdeep Diamond Formation Visualizer

## 超深金刚石包裹体形成过程可视化


将超深金刚石的形成从单一的压力—温度条件，扩展为一个连续的地质过程：


**俯冲板片携带水和碳进入深部 → 660 km 附近板片升温脱水 → 富水流体向冷板片内部迁移 → 再水合与流体分馏 → 氧化还原状态变化 → 金刚石成核和持续生长 → 不同阶段捕获 ringwoodite、bridgmanite 和 ferropericlase 等深部矿物。**


模型的主要科学框架来自 Nestola et al. (2023) 对 Guinea Kankan 超深金刚石提出的含水俯冲板片模型，并结合深部碳循环、过渡带含水 ringwoodite 和 660 km 水饱和矿物组合等天然证据。


---


# 1. 项目目的


超深金刚石是少数能够把地幔过渡带和下地幔物质直接带到地表的天然样品。


与普通岩石不同，金刚石在生长过程中可以封存微米尺度的高压矿物包裹体，因此可以保存：


- 深部矿物组合；

- 压力—温度条件；

- 水和其他挥发分信息；

- 氧化还原状态；

- 俯冲物质来源；

- 深部碳循环过程。


传统课堂讲解通常只展示：


```text
某种包裹体

      ↓

某个压力

      ↓

某个深度
```


但天然超深金刚石记录的实际上是一个动态过程。


本模型希望回答：


> **一个含水、含碳的俯冲板片到达约 660 km 后，如何通过脱水、流体迁移、氧化还原分馏和矿物相变形成金刚石，并使金刚石在不同生长阶段记录不同的深部矿物？**


---


# 2. 科学背景


通常所说的 sublithospheric 或 superdeep diamonds 来自大陆岩石圈以下，部分样品记录的形成深度可以达到地幔过渡带甚至下地幔。


地幔过渡带位于约：


$$
410-660\ {\rm km}
$$
在这一深度范围内，橄榄石体系主要经历：


$$
\mathrm{olivine}
\rightarrow
\mathrm{wadsleyite}
\rightarrow
\mathrm{ringwoodite}
$$
其中 wadsleyite 和 ringwoodite 能够容纳明显高于上地幔橄榄石的 H₂O。


Pearson et al. (2014) 在 Juína 金刚石中首次发现天然含水 ringwoodite，直接证明至少局部地幔过渡带可以达到约 1 wt% H₂O。


到约 660 km：


$$
\mathrm{ringwoodite}
\rightarrow
\mathrm{bridgmanite}
+
\mathrm{ferropericlase}
$$
Gu et al. (2022) 在 Botswana Karowe 金刚石中发现 ringwoodite、ferropericlase 和由 bridgmanite 退变形成的低 Ni enstatite 等多相包裹体，并将其形成条件约束在：


$$
P\approx23.5\ {\rm GPa}
$$
$$
T\approx1650^\circ{\rm C}
$$
即约 660 km 深度，而且矿物学证据表明这一相变发生在富水环境中。


---


# 3. 本模型采用的核心形成机制


本程序最主要依据的是：


**Nestola et al. (2023), Nature — Extreme redox variations in a superdeep diamond from a subducted slab**


研究对象为 Guinea Kankan 的超深金刚石。


该金刚石中发现：


- former bridgmanite 记录；

- ferropericlase；

- 极端富 Mg 的 olivine；

- 对应前体 ringwoodite 的矿物学信息。


这些包裹体记录出约 660 km 附近非常强烈的氧化还原变化。


作者提出：


$$
\boxed{
\text{Dehydration}
\rightarrow
\text{Rehydration}
\rightarrow
\text{Fluid fractionation}
\rightarrow
\text{Extreme reduction}
\rightarrow
\text{Diamond growth}
}
$$
具体而言，变暖的俯冲板片底部首先脱水，产生的富 H₂O 流体向板片内部较冷区域迁移；H₂O 随后被新的含水矿物重新固定，使剩余流体持续分馏并达到极端还原条件，同时沉淀金刚石。随着板片继续升温，周围 ringwoodite 转变为 bridgmanite + ferropericlase，这些矿物随后又被继续生长的金刚石捕获。


---


# 4. 六阶段形成过程


程序把这一过程划分为六个连续动画阶段。


## Stage 1 — Cold slab subduction

### 冷板片俯冲


海洋岩石圈携带：


- H₂O；

- 碳酸盐；

- 有机/无机碳；

- altered oceanic crust；

- 含水地幔矿物；


进入深部地幔。


Regier et al. (2020) 对 Kankan 金刚石包裹体的稳定同位素研究表明，在岩石圈以下至过渡带深度，**碳酸盐化火成洋壳是重要的深部碳载体**，并可形成 carbonate-rich slab melts。


模型中对应：


```text
蓝色板片       = subducting slab

蓝色小颗粒     = water / hydrous component

黑色小颗粒     = subducted carbon

黄色圆点       = tracked slab parcel
```


---


## Stage 2 — Basal warming + dehydration

### 板片底部升温与脱水


板片靠近：


$$
660\ {\rm km}
$$
即：


$$
\text{mantle transition zone}
\leftrightarrow
\text{lower mantle}
$$
边界。


由于下地幔温度较高，较冷板片底部逐渐受热。


含水矿物稳定性降低：


$$
\text{hydrous minerals}
\rightarrow
\text{nominally anhydrous phases}
+
H_2O
$$
因此形成新的富水流体。


程序中表现为：


- 板片底部逐渐变暖；

- 蓝色流体颗粒数量增加；

- `Dehydration` 状态条上升。


---


## Stage 3 — Fluid migration + rehydration

### 流体迁移与再水合


脱水产生的流体并不会简单离开整个板片。


Nestola et al. (2023) 提出的关键机制是：


$$
\text{hot slab underside}
\rightarrow
\text{fluid release}
$$
随后：


$$
H_2O\text{-rich fluid}
\rightarrow
\text{cooler slab interior}
$$
进入较冷区域后：


$$
H_2O
\rightarrow
\text{new hydrous minerals}
$$
即发生 **rehydration**。


因此动画中蓝色流体并不是随机装饰，而是表示：


$$
\text{脱水源区}
\rightarrow
\text{板片内部}
$$
的流体转移。


---


# 5. Stage 4 — Fluid fractionation + diamond nucleation

## 流体分馏与金刚石成核


这是整个模型最关键的阶段。


随着流体进入冷板片内部：


$$
H_2O
$$
被新的含水矿物优先固定。


剩余流体因此持续发生组成分馏。


Nestola et al. (2023) 用这一机制解释 Kankan 金刚石中记录的极端还原条件。


模型中将这一过程概念化为：


$$
\mathrm{fluid}
\rightarrow
\mathrm{fractionation}
\rightarrow
fO_2\downarrow
$$
随后开始：


$$
C_{\rm fluid}
\rightarrow
C_{\rm diamond}
$$
因此中央会出现第一个金刚石晶核。


需要特别说明：


代码中的：


```text
reducing index
```


只是一个归一化教学指标：


$$
0\leq R\leq1
$$
用于表示流体从普通状态向强还原状态演化。


它**不是实际的**：


$$
\log fO_2
$$
也不是 IW、FMQ 等氧逸度缓冲值。


---


# 6. Stage 5 — Diamond growth + inclusion capture

## 金刚石持续生长并捕获包裹体


金刚石形成以后并不是瞬间达到最终大小。


模型将其表示为：


$$
\text{nucleation}
\rightarrow
\text{successive growth zones}
$$
随着流体继续提供碳：


$$
C_{\rm fluid}
\rightarrow
C_{\rm diamond}
$$
金刚石不断长大。


动画中的多层菱形表示：


**successive diamond growth zones**


而不是内部真实晶体结构。


早期生长阶段首先捕获：


### Ringwoodite


$$
(\mathrm{Mg,Fe})_2SiO_4
$$
程序中记作：


```text
Rwd
```


ringwoodite 是：


$$
520-660\ {\rm km}
$$
地幔过渡带的重要高压矿物。


因此：


$$
\text{ringwoodite inclusion}
\Rightarrow
\text{transition-zone origin}
$$
是超深金刚石深度约束中非常重要的一类证据。


---


# 7. Stage 6 — Ringwoodite breakdown + continued growth

## Ringwoodite 分解和后期金刚石生长


板片继续升温并接近或越过 660 km 条件后：


$$
\mathrm{ringwoodite}
\rightarrow
\mathrm{bridgmanite}
+
\mathrm{ferropericlase}
$$
模型将这一过程显示为周围矿物颗粒由绿色：


```text
Ringwoodite
```


逐渐转变为：


```text
purple = Bridgmanite

orange = Ferropericlase
```


金刚石此时仍然继续生长，因此后期生长环带可以捕获：


### Bridgmanite


$$
(\mathrm{Mg,Fe})SiO_3
$$
代码标记：


```text
Bdm
```


以及：


### Ferropericlase


$$
(\mathrm{Mg,Fe})O
$$
代码标记：


```text
fPer
```


Gu et al. (2022) 在天然 Karowe 金刚石中发现 ringwoodite + ferropericlase + bridgmanite-related assemblage，为这一约 660 km 的矿物转换提供了直接天然样品依据。


---


# 8. 为什么深部还原条件能够形成金刚石？


本项目的更广泛地球化学背景还包括经典的：


## Redox freezing


Rohrbach & Schmidt (2011) 的实验表明，来自俯冲岩石圈的 carbonate-rich melts 在进入足够还原的深部地幔后，可以发生：


$$
\mathrm{carbonate}
\rightarrow
\mathrm{diamond}
$$
即：


**redox freezing**


这一过程意味着深部碳不只是受到压力和温度控制，还受到：


$$
fO_2
$$
强烈控制。


因此，超深金刚石形成不能简单表示为：


$$
P+T\rightarrow\text{diamond}
$$
更合理的是：


$$
\boxed{
P+T
+\text{fluid composition}
+fO_2
+\text{water}
+\text{carbon source}
}
$$
共同控制金刚石形成。


---


# 9. 模型界面说明


当前主图由四部分组成。


## Panel A — Mantle context


显示：


- 地表；

- 上地幔；

- 410 km；

- 地幔过渡带；

- 660 km；

- 下地幔；

- 俯冲板片；

- 水；

- 俯冲碳；

- tracked slab parcel；

- 660 km reaction / growth zone。


黄色跟踪点用于帮助观察同一块板片物质随过程推进的位置。


需要注意：


> tracked slab parcel 只是教学用参照点，不是 Lagrangian geodynamic tracer 的真实动力学结果。


---


## Panel B — 660-km reaction zone


这是模型的核心区域。


动态显示：


- slab thermal structure；

- dehydration；

- H₂O-rich fluid generation；

- fluid migration；

- rehydration；

- fluid fractionation；

- reducing environment；

- diamond nucleation；

- diamond growth；

- ringwoodite inclusion；

- bridgmanite inclusion；

- ferropericlase inclusion。


图下方状态栏显示：


```text
Dehydration

Rehydration

Reducing fluid

Diamond growth
```


这些都是归一化的：


$$
0-100\\%
$$
教学指标。


---


## Panel C — Schematic P–T path


右侧 P–T 图展示当前被追踪板片物质的概念路径。


参考深度包括：


$$
410\ {\rm km}
$$
和：


$$
660\ {\rm km}
$$
约 660 km 的模型参考压力设置为：


$$
P\approx23.5\ {\rm GPa}
$$
这与 Gu et al. (2022) 对 Karowe 超深金刚石包裹体的约束一致。


程序中的 P–depth 关系采用简单插值：


| Depth | Pressure |
|---:|---:|
| 250 km | 8.0 GPa |
| 410 km | 13.5 GPa |
| 520 km | 17.8 GPa |
| 660 km | 23.5 GPa |
| 800 km | 29.0 GPa |


该关系仅用于动画导航。


它**不是完整 PREM**，也不是针对特定俯冲带计算得到的压力结构。


---


# 10. Formation timeline


底部时间线显示：


```text
1 Subduction

        ↓

2 Dehydration

        ↓

3 Rehydration

        ↓

4 Diamond nucleation

        ↓

5 Inclusion capture

        ↓

6 Rwd → Bdm + fPer
```


用户可以通过左侧：


```text
Formation process (%)
```


手动浏览形成过程，也可以点击：


```text
▶ 播放全过程
```


自动播放。


---


# 11. 动画变量如何实现？


整个模型使用归一化形成变量：


$$
s\in[0,1]
$$
其中：


$$
s=0
$$
代表过程开始，


$$
s=1
$$
代表当前概念模型的最终形成阶段。


为了让不同过程连续出现，程序使用：


$$
\mathrm{smoothstep}(x)
=
3x^2-2x^3
$$
构造平滑变化。


例如：


```python
dehydration = smoothstep(s, 0.20, 0.39)

rehydration = smoothstep(s, 0.38, 0.58)

reducing = smoothstep(s, 0.46, 0.70)

growth = smoothstep(s, 0.56, 0.98)
```


因此动画不会出现简单的：


```text
0 → 1
```


瞬时跳变，而是连续演化。


---


# 12. Fluid fraction


代码中的流体显示量近似写成：


$$
F_{\rm fluid}
=
0.08
+
0.75D
-
0.48R
+
0.38D_2
$$
其中：


- $D$：第一次 dehydration；

- $R$：rehydration；

- $D_2$：后期 dehydration。


其意义只是：


```text
第一次脱水

→ 流体增加


再水合

→ 自由流体减少


继续加热脱水

→ 流体再次增加
```


这不是质量守恒的真实 reactive-fluid 模型。


系数：


$$
0.75,\ 0.48,\ 0.38
$$
均为课堂可视化参数。


---


# 13. Ringwoodite → Bridgmanite + Ferropericlase


动画后期使用归一化相变变量：


$$
X=\mathrm{smoothstep}(s)
$$
然后表示为：


$$
X_{\rm Rwd}=1-X
$$
$$
X_{\rm Bdm}=0.68X
$$
$$
X_{\rm fPer}=0.32X
$$
这里：


$$
0.68:0.32
$$
仅用于让两类矿物在动画中具有合理的视觉比例。


它**不是天然样品真实 modal abundance**，也不是 Gibbs 自由能计算结果。


研究级应用应使用：


- Perple_X；

- THERMOCALC；

- MAGEMin；

- BurnMan；

- HeFESTo；


等热力学工具计算真实相平衡。


---


# 14. 哪些内容直接来自文献？


| 内容 | 性质 |
|---|---|
| 水和碳通过俯冲进入深地幔 | 文献支持 |
| 碳酸盐化火成洋壳是重要深部碳载体 | Regier et al. 2020 |
| 地幔过渡带可局部富水 | Pearson et al. 2014 |
| 660 km 附近含水板片脱水 | Nestola et al. 2023 |
| 流体进入冷板片内部并再水合 | Nestola et al. 2023 |
| 流体分馏产生极端还原条件 | Nestola et al. 2023 |
| 分馏流体同时沉淀金刚石 | Nestola et al. 2023 |
| ringwoodite → bridgmanite + ferropericlase | 高压矿物学 + Gu et al. 2022 |
| 660 km 可存在水饱和 Rwd–Bdm–fPer 体系 | Gu et al. 2022 |
| reduced mantle 中 carbonate → diamond | Rohrbach & Schmidt 2011 |


---


# 15. 哪些属于简化？


以下部分不要解释为论文直接给出的定量结果：


### Formation progress


```text
0–100 %
```


不代表：


- Myr；

- 实际生长时间；

- 俯冲速度；

- 反应速率。


---


### Fluid particle velocity


动画中的蓝色流体颗粒：


```text
不是实际 Darcy flow
```


没有计算：


$$
\mathbf q
=
-\frac{k}{\mu}
(\nabla P-\rho\mathbf g)
$$
因此不能用于计算真实流量。


---


### Reducing index


```text
0–100 %
```


不是：


$$
\log fO_2
$$
也不是：


$$
\Delta IW
$$
---


### Diamond growth %


不是实际晶体生长率：


$$
\mathrm{\mu m\,yr^{-1}}
$$
只是控制屏幕中金刚石大小。


---


### P–T path


是概念路径。


没有求解：


$$
\rho C_p
\left(
\frac{\partial T}{\partial t}
+
\mathbf u\cdot\nabla T
\right)
=
\nabla\cdot(k\nabla T)
$$
因此不代表完整 slab thermal model。


---


# 16. 安装


推荐 Python：


```text
Python 3.10+
```


安装依赖：


```bash
pip install -r requirements_superdeep_diamond_visualizer.txt
```


或：


```bash
pip install streamlit numpy matplotlib
```


---


# 17. 运行


当前主程序：


```text
superdeep_diamond_formation_visualizer_layout_v4.py
```


运行：


```bash
streamlit run superdeep_diamond_formation_visualizer_layout_v4.py
```


浏览器会自动打开本地 Streamlit 页面。


---


# 18. Requirements


```text
streamlit>=1.40

numpy>=1.26

matplotlib>=3.8
```


---


# 19. 模型核心思想


这个程序最重要的不是精确预测某一颗天然金刚石。


它希望把超深金刚石解释成：


> **深地幔过程的时间胶囊。**


金刚石从开始成核到持续长大期间，周围的：


$$
P
$$
$$
T
$$
$$
H_2O
$$
$$
fO_2
$$
$$
\text{fluid composition}
$$
以及：


$$
\text{mineral assemblage}
$$
都可能发生变化。


因此不同生长阶段捕获的包裹体：


```text
Ringwoodite

Bridgmanite

Ferropericlase
```


不一定代表完全相同的瞬时环境，而可能共同记录了一条：


$$
\boxed{
\text{slab evolution}
\rightarrow
\text{fluid evolution}
\rightarrow
\text{diamond growth history}
}
$$
---


# 20. 主要参考文献


**Nestola, F., Regier, M. E., Luth, R. W., et al. (2023).**

Extreme redox variations in a superdeep diamond from a subducted slab.

*Nature*, **613**, 85–89.

DOI: 10.1038/s41586-022-05392-8.


**Regier, M. E., Pearson, D. G., Stachel, T., Luth, R. W., Stern, R. A., & Harris, J. W. (2020).**

The lithospheric-to-lower-mantle carbon cycle recorded in superdeep diamonds.

*Nature*, **585**, 234–238.

DOI: 10.1038/s41586-020-2676-z.


**Pearson, D. G., Brenker, F. E., Nestola, F., et al. (2014).**

Hydrous mantle transition zone indicated by ringwoodite included within diamond.

*Nature*, **507**, 221–224.

DOI: 10.1038/nature13080.


**Gu, T., Pamato, M. G., Novella, D., Alvaro, M., Fournelle, J., Brenker, F. E., Wang, W., & Nestola, F. (2022).**

Hydrous peridotitic fragments of Earth’s mantle 660 km discontinuity sampled by a diamond.

*Nature Geoscience*.

DOI: 10.1038/s41561-022-01024-y.


**Rohrbach, A. & Schmidt, M. W. (2011).**

Redox freezing and melting in the Earth’s deep mantle resulting from carbon–iron redox coupling.

*Nature*, **472**, 209–212.

DOI: 10.1038/nature09899.


---
