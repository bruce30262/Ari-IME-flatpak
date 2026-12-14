# Ari IME Flatpak 建置與授權

一般使用者請看[安裝說明](../README.md)。若已下載 Release 的 `*_source.tar.zst`，請看[離線重建與重新連結](REBUILD.md)。

## 從打包 repo 建置

在 Linux x86_64 準備 Flatpak、Python 3.11 以上、curl、GNU tar、zstd、patch 和 Cargo。以下指令假設已設定 Flathub，並在 repo 根目錄執行。

```sh
flatpak install flathub org.fcitx.Fcitx5//stable org.kde.Sdk//6.11 org.freedesktop.Sdk.Extension.rust-stable//25.08
KDE_BRANCH=6.11 scripts/build-flatpak.sh
(cd out && sha256sum -c SHA256SUMS)
```

腳本依 [flatpak/dependencies.lock](../flatpak/dependencies.lock) 下載並驗證原始碼，備妥 Cargo 依賴後，在停用網路的 SDK 中編譯。產物為 `out/` 內的 Flatpak、對應原始碼壓縮檔與 SHA256SUMS。重建同一版本會覆蓋同名檔案。

- 若 `out/cache/` 與 Cargo 快取齊備，可在建置指令後加上 `--offline`。平行工作數預設為 6，可透過 `JOBS` 調整。
- 若 Fcitx5 stable 改用其他 Runtime，先用 `flatpak info --show-sdk org.fcitx.Fcitx5//stable` 查詢 SDK，並確認相容的 Rust Extension。
- 更新時同步檢查上游 commit、授權、[版本及修訂號](../flatpak/org.fcitx.Fcitx5.Addon.AriIME.metainfo.xml)，以及 [package.sh](../flatpak/package.sh) 中的 Rust 相依套件與授權檔檢查。

## 打包修補

| 檔案 | 用途 |
|---|---|
| [libchewing-cargo.patch](../patches/libchewing-cargo.patch) | 在準備來源時補上 Cargo.lock 缺少的 cc 依賴，驗證修補前後的雜湊 |
| [private-library.patch](../patches/private-library.patch) | 將函式庫改名為 libari-chewing.so.3，降低與其他外掛衝突的風險 |
| [dictionary.patch](../patches/dictionary.patch) | 讓輸入法與詞庫工具使用擴充套件內的函式庫，並指定系統詞庫位置 |
| [tray-icon.patch](../patches/tray-icon.patch) 與 [tray_icon.h](../patches/tray_icon.h) | 將 SVG 暫存於 Fcitx5 共用執行目錄，讓桌面面板讀取圖示 |

## GitHub Actions

[工作流程](../.github/workflows/flatpak.yml) 支援手動執行，也會在推送至 `main`、`feature/**` 或向 `main` 提出 PR 時建置，檢查套件內容、私有路徑及實際輸入。測試產物 `ari-flatpak-x86_64` 保留七天。只有推送與套件版本一致、指向 `main` 歷史中提交的 `flatpak-v*` 標籤，才會在驗證通過後發布。

## 來源與授權

| 項目 | 來源及授權 | 打包處理 |
|---|---|---|
| Ari IME 2.9.0 | [上游授權聲明](https://github.com/kaiyasi/Ari-IME/blob/v2.9.0/LICENSING.md)，GPL-3.0-only | 保留 [LICENSE](https://github.com/kaiyasi/Ari-IME/blob/v2.9.0/LICENSE)、作者及修改聲明。圖示來自上游 data/ari-ime.svg，未見獨立授權標示 |
| context-model.bin | [模型來源及變更說明](https://github.com/kaiyasi/Ari-IME/blob/v2.9.0/data/context-model.md)，CC BY-SA 4.0 | 原樣附上模型說明、署名及授權連結。若修改模型，標示變更並依相同條款散布 |
| libchewing 0.13.1 | [正式發行版](https://codeberg.org/chewing/libchewing/releases/tag/v0.13.1)，LGPL-2.1-or-later | 以共享函式庫載入，保留 COPYING、作者及修改紀錄，提供對應原始碼和重新連結方式 |
| 新酷音字詞資料 | 該版 data/dict/chewing 下四份 CSV 各自標示 LGPL-2.1-or-later | 從 word、tsi、alt、mini 產生 .dat，保留各檔著作權聲明。swkb.dat、symbols.dat 來自 data/misc，隨附 libchewing 的授權說明 |
| Corrosion | [固定提交](https://github.com/corrosion-rs/corrosion/tree/b1fab721655c5c4b1b08a083d3cd29f163af75d0)，MIT | 僅建置使用，重散布工具原始碼時保留授權 |
| Rust crates | libchewing 的 Cargo.lock 與各 crate 內的授權檔 | 依正式目標及 features 確認連入的套件，包含 MIT、Apache-2.0 選項及 Zlib，彙整實際適用的 notices |

只納入上述六個字詞及符號資料檔。另附的 data/dict/moe 是教育部《國語辭典簡編本》，有獨立的 CC BY-ND 3.0 TW 說明，不納入 Extension。不要直接打包整個建置目錄或 SDK。

發布頁隨附 [可重建的原始碼](REBUILD.md)。CI 會解開該壓縮檔，直接使用其中的程式、依賴與修補編譯發布套件。參見 [GPLv3 第 6 節](https://spdx.org/licenses/GPL-3.0-only.html)、[LGPLv2.1 第 6 節](https://spdx.org/licenses/LGPL-2.1-or-later.html) 和 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。

## 修補檔的授權

Ari IME 的原始碼片段與衍生修補沿用 [GPL-3.0-only](../licenses/GPL-3.0.txt)，libchewing 的原始碼片段與衍生修補沿用 [LGPL-2.1-or-later](../licenses/libchewing-COPYING)。上游作者及修改內容見[修改紀錄](../flatpak/CHANGES)與發布來源包中的原始檔。上述授權各自適用於對應元件。
