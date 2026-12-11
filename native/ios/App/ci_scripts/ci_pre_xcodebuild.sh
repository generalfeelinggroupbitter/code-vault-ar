#!/bin/sh
# Xcode Cloud runs this just before building: give every build its own number.
set -e
if [ -n "$CI_BUILD_NUMBER" ]; then
  /usr/libexec/PlistBuddy -c "Set :CFBundleVersion $CI_BUILD_NUMBER" "$CI_PRIMARY_REPOSITORY_PATH/native/ios/App/App/Info.plist"
fi
