// SPDX-License-Identifier: GPL-3.0-only
#pragma once

#include <cstdlib>
#include <filesystem>
#include <string>
#include <unistd.h>

// A host tray cannot resolve the extension's hicolor theme inside /app.
// Flatpak shares its per-app runtime directory at the same path on both sides.
class AriTrayIcon {
public:
    AriTrayIcon() {
        const auto *runtime = std::getenv("XDG_RUNTIME_DIR");
        if (!runtime || *runtime != '/') {
            return;
        }
        std::string dir = std::string(runtime) + "/app/org.fcitx.Fcitx5/ari-XXXXXX";
        if (!mkdtemp(dir.data())) {
            return;
        }
        const auto icon = dir + "/ari-ime.svg";
        std::error_code ec;
        if (std::filesystem::copy_file(ARI_TRAY_SVG, icon, ec)) {
            directory_ = dir;
            path_ = icon;
        } else {
            unlink(icon.c_str());
            rmdir(dir.c_str());
        }
    }

    ~AriTrayIcon() {
        if (!path_.empty()) {
            unlink(path_.c_str());
            rmdir(directory_.c_str());
        }
    }

    AriTrayIcon(const AriTrayIcon &) = delete;
    AriTrayIcon &operator=(const AriTrayIcon &) = delete;
    const std::string &path() const { return path_; }

private:
    std::string directory_;
    std::string path_;
};
