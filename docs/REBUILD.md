# 從發行版原始碼重建 Ari IME

下載同一版的 `*_source.tar.zst` 和 `SHA256SUMS`。這份壓縮檔包含 Ari、libchewing、Corrosion、Rust 相依原始碼及建置腳本，不用另抓 Cargo 套件。GitHub 自動產生的 Source code 只包含打包專案，未包含 Ari IME 與相依套件的原始碼。

在 Linux x86_64 安裝 Flatpak、Python 3.11 以上、GNU tar 和 zstd。設定 Flathub 後，於只放一個版本的下載目錄執行以下指令。確認校驗結果列出原始碼檔並顯示 OK 後再解壓縮。

```bash
sha256sum --ignore-missing -c SHA256SUMS
flatpak install flathub org.fcitx.Fcitx5//stable org.kde.Sdk//6.11 org.freedesktop.Sdk.Extension.rust-stable//25.08
tar --zstd -xf fcitx5-ari-ime_*_source.tar.zst
KDE_BRANCH=6.11 bash fcitx5-ari-ime_*/build-prepared.sh
```

建置需要 Fcitx5 stable 的 SDK 分支仍為 6.11。結果會寫入目前目錄，請先移開同名套件。不同工具鏈、建置路徑及封裝時間可能造成校驗值不同。

## 修改及重新連結

解開後的 `ari/` 是 Ari IME 的建置來源，`libchewing/` 已套用 `patches/libchewing-cargo.patch`。修改需要的檔案後重新執行上面的 build-prepared.sh。建置時會在沙盒內的副本套用 `patches/` 內的其餘三份修補，從 libchewing 原始碼產生 libari-chewing.so.3，再重新連結插件和詞庫工具。替換函式庫時須保留所需 API、ABI 和詞庫格式。修改介面或用其他版本時請同步調整修補及版本檢查。使用相同安裝範圍重新安裝自建套件，再重啟 Fcitx5。

變更紀錄見 `flatpak/CHANGES`，來源版本及校驗值見 `flatpak/dependencies.lock`。Ari 與模型授權見 `ari/LICENSING.md` 和 `ari/data/context-model.md`，libchewing 授權見 `libchewing/COPYING`。各 Rust 套件在 `libchewing/vendor/` 保留各自授權。此來源包排除了不參與建置的教育部詞庫資料，請使用上述腳本指定的建置目標。
