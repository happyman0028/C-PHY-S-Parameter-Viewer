## English

**Updated v1.5 build** — Download the EXE again if you have the earlier v1.5 build.

- Choose English or Traditional Chinese in Plot Settings. Preview interface scaling from 70% to 100% without restarting. Excel export stays in English.
- In Add Trace, use **multiple** to search filenames, sort numbered files naturally and save named groups. Save Workspace keeps your groups for the next session.

Download **C-PHY-S-Parameter-Viewer-v1.5.exe** under Assets and run it on Windows. Python and Microsoft Excel are not required to create workbooks.

- **Export Excel** combines all plots in one .xlsx workbook. Each parameter and display format gets a separate sheet, such as `Sxx21_1R(dB)` or `Sxx21_1R(degree)`. Each dataset appears once per sheet, even if the same trace appears in multiple plots.
- **Summary** links to the data sheets and records source filenames, original frequency ranges, spacing, point counts, port mappings, reference impedances and coverage warnings.
- **Frequency Settings** lets you choose the common range or full range, then specify Step or Points in a shared MHz grid. Points includes both endpoints. Step includes Stop by default, with a shorter final interval when needed.
- **Complex Linear** interpolates real and imaginary components before converting to the selected display format. Cells outside each measured range stay blank. Group delay needs at least three in-range output points.
- **Preview** shows dataset details, sheets and point counts. Hidden traces are excluded by default. Select Include hidden traces to include curves hidden through either the trace table or legend. Checkboxes, radio buttons and alternating rows are easier to read in both themes.

## 繁體中文

**v1.5 更新版** — 已下載舊版 v1.5 的使用者請重新下載 EXE。

- 在圖表設定切換繁體中文與英文，介面縮放可即時預覽 70% 至 100%，無須重新啟動。Excel 匯出維持英文。
- 在「新增曲線」按「多選」，可搜尋檔名、依數字自然排序及儲存命名群組。儲存工作區後，下次載入即可重用群組。

請從 Assets 下載 **C-PHY-S-Parameter-Viewer-v1.5.exe**，在 Windows 直接執行。匯出活頁簿無須另外安裝 Python 或 Microsoft Excel。

- **Export Excel** 將所有圖表整合至一份 .xlsx。依參數與顯示格式分頁，例如 `Sxx21_1R(dB)`、`Sxx21_1R(degree)`。相同曲線跨圖重複時，每個 Dataset 在該分頁只占一欄。
- **Summary** 提供分頁連結，記錄原始檔名、起迄頻率、間距、點數、埠位對應、參考阻抗及量測範圍警告。
- **Frequency Settings** 可選共同範圍或完整範圍，再用 Step 或 Points 設定共用的 MHz 頻率軸。Points 包含兩端點。Step 預設包含截止頻率，無法整除時最後一段會較短。
- **Complex Linear** 分別對實部與虛部做線性插值，再換算為圖表選用的顯示格式。超出原始量測範圍的儲存格留白。群延遲需要至少三個落在量測範圍內的輸出點。
- **匯出預覽** 顯示資料集明細、分頁與點數。預設略過隱藏曲線，勾選 Include hidden traces 可納入在曲線表或圖例中隱藏的曲線。改善深淺色模式下勾選框、單選鈕與表格隔行的對比。
