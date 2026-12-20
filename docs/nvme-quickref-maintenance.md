# NVMe 圖表判讀與情境練習：維護方式

題庫講觀念，這個系列教怎麼讀規格圖表。共 7 冊、45 個情境、117 張登記過的圖表，每冊有三個版本：繁中詳細版（`DOCS/nvme-quick-reference/`）、中文和英文重點版（`_posts/`）。

## 內容放在哪裡

| 檔案 | 內容 |
|---|---|
| `.ai/nvme-quickref/volumes/<冊>.md` | 一冊的全部文字和圖，格式寫在 `scripts/nvme_figure_volume.py` 開頭 |
| `.ai/nvme-quickref/figures.json` | 117 張圖的圖號、章節、頁碼、中文名稱和搜尋詞 |
| `.ai/nvme-quickref/volume-evidence.json` | 引用位置的頁面雜湊，由核對程式產生 |
| `scripts/build_nvme_quickref.py` | 產生 24 個頁面，畫圖和表格沿用題庫的 `nvme_qa_volume.py` |

## 寫作規則（2026-12-20）

- 每個情境固定四段：答案、要看哪幾張圖表、照著圖表讀、容易讀錯。答案直接顯示。
- 從工作情境開場，配一張有編號的主圖，文字照編號走。粗體每個情境最多一處。
- 只講觀念，不放十六進位數值和換算。題庫講過的觀念只留一句，用 `[[Q54]]` 連過去。
- 沒有情境打開的圖，在冊尾的 `=== figures` 用一句話說明。每張圖在每個版本都要有固定位置，題庫會連到這裡。
- 表格前面的幾段常寫著適用條件。例如 SMART 的「沒有 namespace 專屬資訊」只寫在 Figure 213 前面，不在表格裡。

## 修改之後

```sh
python3 -B scripts/build_nvme_quickref.py
python3 -B scripts/nvme_quickref_sources.py --source-dir <PDF_DIR> --refresh
python3 -B -m unittest tests.test_nvme_quickref
```

`--source-dir` 需要本機的三份規格 PDF；沒有 PDF 時，用 `--check` 比對登記的內容。PDF 和擷取的文字不能放進這個公開的 repository。
