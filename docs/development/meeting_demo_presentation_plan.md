# 會議紀錄 Demo 呈現計畫

Last updated: 2026-10-14

## 目標

把會議紀錄 demo 呈現成一條清楚的本地 AI 流程：手機只作為穩定的錄音與上傳入口，
N1-655 負責本地處理，最後由大屏讀取 N1-655 上的結果。

建議主敘事：

> 手機負責成熟穩定的會議收音，N1-655 接收錄音檔後在本地完成說話人分離、ASR、
> 會議摘要，並把結果直接呈現在大屏上。

## 角色分工

| 部分 | Demo 角色 | 原因 |
| --- | --- | --- |
| 手機 App | 錄音、填 metadata、上傳、通知、備用查看 | 手機音頻 3A 成熟，降低現場翻車風險。 |
| N1-655 | 本地 AI 處理與結果保存 | 清楚呈現設備價值：diarization、ASR、summary、本地 archive。 |
| 大屏 browser | 主要展示畫面 | 避免觀眾誤解結果是手機或雲端產生。 |

## 建議演示流程

1. 先把 N1-655 準備好：`meeting_minutes` graph、speech models、board services。
2. 大屏打開板子的 dashboard：`http://<board-ip>:8765/`
3. 手機 App 先確認板子 IP 設定正確。
4. 現場錄一段短會議，建議 1 到 2 分鐘。
5. 手機結束錄音並上傳。
6. 大屏保持顯示 dashboard，讓觀眾看到狀態從 received、處理中到 archived。
7. 完成後，在大屏展示摘要、說話人數、話題摘要和帶時間戳的逐字稿。
8. 如果現場處理時間較長，切到板子上預先準備好的完成會議作為保底。

## 大屏畫面設計

大屏不做手機鏡像，而是做板端處理 dashboard：

- 頂部：N1-655 local meeting AI、會議標題、目前處理狀態。
- 指標列：本地 pipeline 狀態、話題進度、說話人數、錄音長度。
- 左側：最近會議列表，最新上傳在最上方。
- 主區：會議摘要與話題摘要。
- 逐字稿區：時間戳、匿名說話人標籤、逐字稿內容。
- 空狀態：顯示等待手機上傳，讓板子看起來已經 ready。

## 避免事項

- 不要只在手機上展示結果，否則設備價值不明顯。
- 不要稱為「聲紋識別真人身份」，應稱為 speaker diarization / 說話人分離。
- 不要把唯一展示建立在長時間 live recording 上。
- 在音頻前端還不穩前，不要強迫 N1-655 直接負責現場收音。

## 保底策略

演示保留兩條路：

- Live path：手機現場短錄音，上傳到 N1-655，由板子 live 處理。
- Fallback path：板子上預先保留一場完成的會議，用來保證展示節奏。

## 實作計畫

1. 在 `meeting_uploader` 服務內新增 board-hosted dashboard。
2. 沿用既有 API，不新增資料格式：
   - `GET /meetings`
   - `GET /meeting/{meeting_id}`
   - `GET /meeting/{meeting_id}/minutes.txt`
3. Dashboard 每幾秒輪詢一次，自動選最新會議。
4. 完成狀態直接讀 `GET /meeting/{meeting_id}` 回傳的 `record` 欄位。
5. 手機 App 不必大改；現有錄音、上傳、狀態刷新、通知流程已足夠支撐 demo。

## 對外說法

- 手機是 microphone/controller，N1-655 是 local AI processor。
- 說話人標籤是匿名 speaker diarization，不是身份識別。
- 大屏結果直接從 N1-655 讀取，展示的是設備端處理結果。
- Live run 證明 pipeline，預製結果保證 demo 節奏。

