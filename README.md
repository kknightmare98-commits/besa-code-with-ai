# 5G 信号可视化看板（Code with AI 海选交付）

基于 Streamlit + Pydeck 的本地 Web 看板，读取 `data/signal_samples.csv`，在地图上按 **RSRP** 着色展示路测点，并提供频段/RSRP 联动筛选、3D 柱状「极客视图」及数据图表。

## 功能概览

| 模块 | 说明 |
| --- | --- |
| **数据加载** | 使用 `pandas` 读取 CSV（字段含经纬度、Band、RSRP、终端类型、下载速率等） |
| **2D 地图** | Pydeck `ScatterplotLayer`：经纬度打点；**RSRP > -90 绿色，RSRP < -110 红色**，中间为黄橙过渡 |
| **数据概览** | 各频段采样点柱状图 + 终端类型占比饼图（随筛选实时更新） |
| **进阶·侧边栏** | 频段多选、RSRP 双滑块；筛选后地图与图表同步刷新 |
| **进阶·3D** | `ColumnLayer`：柱体高度随 **Download_Mbps** 变化，颜色规则与 2D 一致 |
| **测试** | `pytest tests/test_signal_utils.py` |

## 环境与依赖

- Python 3.10+（推荐 3.11）
- 依赖见 `requirements.txt`

```bash
pip install -r requirements.txt
```

## 运行

在项目根目录（本 README 所在目录）执行：

```bash
streamlit run app.py
```

浏览器将打开本地页面（默认 `http://localhost:8501`）。

## 测试

```bash
pytest tests/test_signal_utils.py -v
```

## 交付物清单（赛事要求）

1. **源代码**：`app.py`、`signal_utils.py`、`tests/`、`requirements.txt`
2. **说明文档**：本 README
3. **运行截图**：建议在 `screenshots/` 下放置 2～3 张（地图、侧边栏筛选、3D 页签）
4. **Agent 日志**：见 `AI_PROMPTS.md`

## Git 进度标签（赛事打卡）

```bash
git add .
git commit -m "feat: 5G dashboard basic/advanced"
git tag basic-done
git push origin basic-done
git tag advanced-done
git push origin advanced-done
```

---

## 附录：赛题原文（Code with AI · 5G 信号可视化看板挑战）

### 一、比赛背景

**“还在头疼繁琐的代码逻辑？还在为写详设文档发愁？快来试试 AI Coding Agent！”**

为了在商用交付中全面推广 AI Coding Agent（智能编程助手），提升部门整体研发效能，我们特别策划了本次“Code with AI”挑战赛！本次海选赛不以考察复杂的底层算法为目的，而是希望鼓励大家跳出传统的代码编写模式，体验如何像“产品经理”一样用自然语言指挥 AI 帮你干活。

### 二、赛题详情

利用 AI 工具与纯 Python 框架（推荐 Streamlit），将 5G 路测数据转化为交互式 Web 看板。

**输入数据**：`data/signal_samples.csv`（经纬度、小区 ID、Band、RSRP、SINR 等）。

**基础关卡**：pandas 读数；交互地图经纬度打点且 **按 RSRP 变色**；地图下图表统计频段或终端占比。

**进阶关卡**：侧边栏筛选并联动地图与图表；3D 地图柱高随下载速率；注释与单元测试。

**提交打卡**：`git tag basic-done` / `git tag advanced-done` 并推送远程。

### 三、赛制说明

- 海选报名时间、比赛截止时间等以主办方最新通知为准。
- 组队形式：**3 人一组**。

### 四、小白速成提示

1. 使用 Cursor / Copilot 等 Agent，用自然语言描述需求迭代。
2. 终端运行：`streamlit run app.py`。
