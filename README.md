# 不准笑：歡喜的告別式

手機網頁遊戲。阿公走之前跟你打賭：「我的告別式，你一定會笑出來。輸的人，要陪阿嬤吃飯。」
現在是他的告別式，用手指拉住自己的臉，忍住。

**直接玩：https://gajuioredvmn.github.io/dont-laugh/**　（直拿手機，記得開聲音）

## 怎麼玩

| 臉怎麼了 | 你要做的 |
|---|---|
| 嘴角翹起來 | 按住嘴角往下拉，左右各拉各的 |
| 鼻孔張大、快噴氣 | 按住鼻子 |
| 臉頰鼓起來 | 兩邊一起按扁；只按一邊，氣會跑到另一邊 |
| 有人盯著你看 | 照畫面上的提示：板著臉，或把兩邊嘴角往下拉裝難過 |
| 冒出好笑的念頭 | 戳破泡泡 |
| 快忍不住 | 點衛生紙，假裝在哭 |

共六幕：開場、致詞、鞠躬、擲筊、默哀、影片。每一幕中間都有存點。破關後會開「真・不准笑」。

## 檔案

```
index.html、js/、*.json、*.jpg、*.mp3   遊戲本體，GitHub Pages 直接跑這些
source/src/       原始碼（改這裡，不要改最外層的 js/）
source/build.py   打包：source/src → index.html 和 js/
source/test/      模擬玩家和截圖工具
source/voice/     台詞、配音腳本、每個角色的參考聲音
source/make/      產生人物、靈堂、音樂、音效的腳本
CREDITS.md        用到的開放素材和授權
```

| 程式 | 內容 |
|---|---|
| `story.js` | 六幕的劇情、出招順序、手指上限 |
| `face.js` | 臉的操作、笑意、難度數值（`TUN` 一般、`TUH` 真・不准笑） |
| `direct.js` | 演出：阿公的手、麥克風、假牙、筊、罐頭 |
| `close.js` | 湊到鏡頭前的人、阿公本人拉臉 |
| `panel.js` | 漫畫格的位置、大小、網點 |
| `core.js` | 場景、鏡頭表、角色 |
| `main.js` | 流程、開場、結局、群組聊天、介面 |
| `actor.js` `head.js` `prop.js` `stage.js` `film.js` | 身體手臂、頭、道具、靈堂、黑白底片畫面 |

## 改完怎麼打包、怎麼測

```bash
pip install fonttools brotli playwright pillow
python3 source/build.py                     # 打包
python3 -m http.server 8123                 # 在最外層開，瀏覽器看 http://127.0.0.1:8123/
python3 source/test/sim.py '慢:{"rt":0.95,"sd":0.3,"miss":0.2,"drag":0.4}'            # 一般模式
HARD=1 python3 source/test/sim.py '快:{}'                                             # 真・不准笑
```

`sim.py` 會讓模擬玩家從第一幕玩到最後，列出每一幕的秒數、最高笑意、失敗次數、同時用到幾根手指。
測試要用 Chrome，路徑寫在 `source/test/` 裡面（`/usr/bin/google-chrome`）。

## 改的時候要守住的事

- 主畫面永遠是主角的臉，像自拍。旁邊發生的事用漫畫格插進來，格子要小，**不能遮到主角的臉**。
- 旁邊的人可以整個人湊過來，不能只伸長脖子。
- **不能穿模**；手和手腕不能折成 90 度。
- 平常兩根手指，**最多三根**。
- 劇情只有一個原因：跟阿公的賭。怪事是阿公當場作弊，玩家要看得到他的手。全場黑白，他的手是彩色的。
- 只有小表弟和主角看得到阿公。

## 配音

台詞在 `source/voice/script.py`，畫面上顯示的字在 `source/voice/disp.txt`。聲音用 VoxCPM2 產生，`source/voice/ref/` 是每個角色的參考聲音，新台詞用它才會是同一個人。

**要用簡體字餵它**：繁體的「賭、輸、騙」常常會念錯；「筊」要寫成「角」，「嬤」要寫成「妈」。

`source/make/` 和 `source/voice/` 裡的腳本還是原本的工作路徑（`/home/claude/game`、`/home/claude/tts`、`/home/claude/dl`），要重跑得先改路徑，並準備 CREDITS 裡列的原始素材。只改玩法和劇情用不到。
