#!/bin/sh
# Xcode Cloud runs this right after it downloads the code.
# It installs the app's JavaScript parts and the iPhone libraries (CocoaPods) so Xcode can build.
set -e
export HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_AUTO_UPDATE=1
command -v node >/dev/null 2>&1 || brew install node
command -v pod >/dev/null 2>&1 || brew install cocoapods
cd "$CI_PRIMARY_REPOSITORY_PATH/native"
npm install --no-audit --no-fund
npx cap sync ios
