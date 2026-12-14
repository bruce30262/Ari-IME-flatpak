# Ari IME for Fcitx5 Flatpak

在 Linux 上用注音和英文混合輸入。這是 [Ari IME](https://github.com/kaiyasi/Ari-IME) 的非官方打包版，主要供個人使用，由第三方獨立維護，與上游團隊無隸屬關係。

適用於 **x86_64 的 Flatpak 版 Fcitx5 stable**。套件已包含詞庫與上下文模型，安裝後可離線輸入，無須編譯或下載 SDK。

## 安裝

1. 確認已安裝並使用 [Flatpak 版 Fcitx5](https://flathub.org/apps/org.fcitx.Fcitx5)。執行 `flatpak ps` 應能看到 `org.fcitx.Fcitx5`。若正在使用原生版 Fcitx5，請參考[上游安裝說明](https://github.com/kaiyasi/Ari-IME#readme)。避免同時啟動兩個版本。
2. 從 [Releases](https://github.com/bruce30262/Ari-IME-flatpak/releases/latest) 下載同一版的 **.flatpak** 和 **SHA256SUMS**，放在同一個空目錄。開啟該目錄的終端機，執行下列指令。

   ```sh
   sha256sum --ignore-missing -c SHA256SUMS
   ```

3. 確認輸出列出下載的 .flatpak 且校驗成功，再為目前使用者安裝。

   ```sh
   flatpak install --user ./fcitx5-ari-ime_*_x86_64.flatpak
   ```

4. 重啟 Flatpak 版 Fcitx5 或登出再登入。開啟 Fcitx5 設定，取消「只顯示目前語言」，搜尋 **Ari IME** 並加入目前的輸入法群組。
5. 切換到 Ari IME，輸入 `su3cl3` 後按 Enter，應送出「你好」。更多按鍵說明見[上游使用指南](https://github.com/kaiyasi/Ari-IME/blob/v2.9.0/docs/quickstart-zh-TW.md)。

若需要讓整台電腦的使用者都能使用，將安裝、更新與移除指令的 `--user` 改成 `--system`。兩個範圍擇一即可。

## 更新與移除

若已安裝舊版社群套件，沿用原本的安裝範圍即可，Extension ID 仍為 `org.fcitx.Fcitx5.Addon.AriIME`。

從 Releases 下載新版及校驗檔，放入新的空目錄，重做上面的校驗、安裝與重啟步驟。單檔安裝的 Ari 需手動更新。可用下列指令查看版本與安裝範圍。

```sh
flatpak list --columns=application,version,installation | grep org.fcitx.Fcitx5.Addon.AriIME
```

移除時先從 Fcitx5 設定移除 Ari IME，再執行以下指令並重啟 Fcitx5。

```sh
flatpak uninstall --user org.fcitx.Fcitx5.Addon.AriIME
```

單獨移除擴充套件會保留個人詞庫。預設資料位於 `~/.var/app/org.fcitx.Fcitx5/config/ari-ime/`，若要備份，請先結束 Fcitx5 再複製整個目錄。

## 相容性與原始碼

目前使用 KDE SDK 6.11 建置，在 Fcitx5 5.1.25、KDE Platform 6.11 和 X11 測試。若設定中找不到 Ari，先確認 `flatpak ps` 的執行中程式，再用 `flatpak info --show-runtime org.fcitx.Fcitx5` 檢查執行環境。

[建置與相依套件](docs/DEPENDENCIES.md) · [從原始碼重建](docs/REBUILD.md)

## 授權

本專案自行撰寫的打包腳本、建置工具、GitHub Actions 工作流程與測試程式採用 [GPL-3.0-only](LICENSE)（僅限第 3 版）。

Ari IME、libchewing、詞庫、上下文模型及其他第三方元件各自沿用原有授權。詳見[來源與授權](docs/DEPENDENCIES.md#來源與授權)。
