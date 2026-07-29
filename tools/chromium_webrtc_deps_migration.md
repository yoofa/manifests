# Chromium/WebRTC non-Git DEPS migration report

- Chromium tag: `150.0.7871.63`
- Chromium DEPS: https://chromium.googlesource.com/chromium/src/+/refs/tags/150.0.7871.63/DEPS
- WebRTC revision: `1f975dfd761af6e5d76d28333191973b258d82a8`
- WebRTC DEPS: https://webrtc.googlesource.com/src/+/1f975dfd761af6e5d76d28333191973b258d82a8/DEPS
- This generated DEPS intentionally contains only direct CIPD entries; recursive DEPS may add GCS objects.
- `recursedeps` manages buildtools and instrumented_libs transitive artifacts.
- Hooks install the Linux amd64 sysroot during `gclient sync`.

## Selected entries

| Workspace path | Source |
| --- | --- |
| `buildtools/linux64` | WebRTC |
| `buildtools/mac` | WebRTC |
| `buildtools/reclient` | WebRTC |
| `buildtools/win` | WebRTC |
| `third_party/android_build_tools/aapt2/cipd` | WebRTC |
| `third_party/android_build_tools/bundletool/cipd` | WebRTC |
| `third_party/android_build_tools/error_prone/cipd` | WebRTC |
| `third_party/android_build_tools/error_prone_javac/cipd` | WebRTC |
| `third_party/android_build_tools/manifest_merger/cipd` | WebRTC |
| `third_party/android_build_tools/nullaway/cipd` | WebRTC |
| `third_party/android_deps/autorolled/cipd` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/com_android_tools_common` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/com_android_tools_layoutlib_layoutlib_api` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/com_android_tools_sdk_common` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/com_google_android_apps_common_testing_accessibility_framework_accessibility_test_framework` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/com_googlecode_java_diff_utils_diffutils` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/com_squareup_javapoet` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/net_bytebuddy_byte_buddy` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/net_bytebuddy_byte_buddy_agent` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_ccil_cowan_tagsoup_tagsoup` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_checkerframework_checker_compat_qual` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_jetbrains_kotlin_kotlin_android_extensions_runtime` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_jetbrains_kotlin_kotlin_parcelize_runtime` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_jsoup_jsoup` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_mockito_mockito_android` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_mockito_mockito_core` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_mockito_mockito_subclass` | WebRTC Android DEPS |
| `third_party/android_deps/cipd/libs/org_objenesis_objenesis` | WebRTC Android DEPS |
| `third_party/android_sdk/public` | WebRTC |
| `third_party/android_toolchain/ndk` | WebRTC |
| `third_party/androidx/cipd` | WebRTC |
| `third_party/google-java-format/cipd` | Chromium |
| `third_party/jdk/current` | WebRTC |
| `third_party/jdk11` | WebRTC |
| `third_party/kotlin_stdlib/cipd` | WebRTC |
| `third_party/kotlinc/current` | WebRTC |
| `third_party/ninja` | WebRTC |
| `third_party/r8/cipd` | WebRTC |
| `third_party/r8/d8/cipd` | WebRTC |
| `third_party/turbine/cipd` | WebRTC |

## Unresolved reviewed entries

| Workspace path | Upstream DEPS path | Expected type |
| --- | --- | --- |
| `tools/clang/dsymutil` | `src/tools/clang/dsymutil` | `cipd` |
