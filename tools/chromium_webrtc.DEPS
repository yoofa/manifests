# Generated from Chromium/WebRTC DEPS; do not edit.
# Chromium tag: 150.0.7871.63
# Chromium DEPS: https://chromium.googlesource.com/chromium/src/+/refs/tags/150.0.7871.63/DEPS
# WebRTC revision: 1f975dfd761af6e5d76d28333191973b258d82a8
# WebRTC DEPS: https://webrtc.googlesource.com/src/+/1f975dfd761af6e5d76d28333191973b258d82a8/DEPS
# This file intentionally excludes Git dependencies; repo manages those.

gclient_gn_args_file = 'build/config/gclient_args.gni'

gclient_gn_args = [
  'android_ndk_version',
  'generate_location_tags',
]

vars = {
  'android_ndk_version': Str('2@30.0.14608247'),
  'checkout_android': True,
  'checkout_linux': True,
  'checkout_mac': True,
  'checkout_win': True,
  'generate_location_tags': True,
  'non_git_source': True,
}

deps = {
  'buildtools/linux64': {
    'condition': 'checkout_linux',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'gn/gn/linux-${{arch}}',
        'version': 'git_revision:3357c4f51b1a9e676378c695dd9c7e9911c35ee6',
      },
    ],
  },
  'buildtools/mac': {
    'condition': 'checkout_mac',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'gn/gn/mac-${{arch}}',
        'version': 'git_revision:3357c4f51b1a9e676378c695dd9c7e9911c35ee6',
      },
    ],
  },
  'buildtools/reclient': {
    'condition': 'not (host_os == "linux" and host_cpu == "arm64")',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'infra/rbe/client/${{platform}}',
        'version': 're_client_version:0.185.0.db415f21-gomaip',
      },
    ],
  },
  'buildtools/win': {
    'condition': 'checkout_win',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'gn/gn/windows-amd64',
        'version': 'git_revision:3357c4f51b1a9e676378c695dd9c7e9911c35ee6',
      },
    ],
  },
  'third_party/android_build_tools/aapt2/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_build_tools/aapt2',
        'version': 'yfxf90-dNwgtoT5PFTDA5BUz9mvuYdTImnJF1K-jaeMC',
      },
    ],
  },
  'third_party/android_build_tools/bundletool/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_build_tools/bundletool',
        'version': '7Vo6ZzIxIaC51ATTBlo_KUkgxJCmmGmXAijlVkXUTpAC',
      },
    ],
  },
  'third_party/android_build_tools/error_prone/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_build_tools/error_prone',
        'version': '5LT7YVOgqLmYI9V5ReZJ74kOwqYZSRFfXVOTnd0tn1cC',
      },
    ],
  },
  'third_party/android_build_tools/error_prone_javac/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_build_tools/error_prone_javac',
        'version': '7EcHxlEXEaLRWEyHIAxf0ouPjkmN1Od6jkutuo0sfBIC',
      },
    ],
  },
  'third_party/android_build_tools/manifest_merger/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_build_tools/manifest_merger',
        'version': 'kXDptsf0N8huwxqHKJtpVxfnt1dTqjw9EhGPkqMEtpkC',
      },
    ],
  },
  'third_party/android_build_tools/nullaway/cipd': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_build_tools/nullaway',
        'version': 'b9m7ApRmCTmva5Hpz3QMs_2ZIHlZqCGSGc6Ok2RRXbYC',
      },
    ],
  },
  'third_party/android_deps/autorolled/cipd': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/autorolled',
        'version': '9jww7AynGncJZp0_pW5vRvCgDiaqjtaOK4KeyZC3sscC',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/com_android_tools_common': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/com_android_tools_common',
        'version': 'version:2@30.2.0-beta01.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/com_android_tools_layoutlib_layoutlib_api': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/com_android_tools_layoutlib_layoutlib_api',
        'version': 'version:2@30.2.0-beta01.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/com_android_tools_sdk_common': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/com_android_tools_sdk_common',
        'version': 'version:2@30.2.0-beta01.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/com_google_android_apps_common_testing_accessibility_framework_accessibility_test_framework': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/com_google_android_apps_common_testing_accessibility_framework_accessibility_test_framework',
        'version': 'version:2@4.0.0.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/com_googlecode_java_diff_utils_diffutils': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/com_googlecode_java_diff_utils_diffutils',
        'version': 'version:2@1.3.0.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/com_squareup_javapoet': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/com_squareup_javapoet',
        'version': 'version:2@1.13.0.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/net_bytebuddy_byte_buddy': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/net_bytebuddy_byte_buddy',
        'version': 'version:2@1.17.6.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/net_bytebuddy_byte_buddy_agent': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/net_bytebuddy_byte_buddy_agent',
        'version': 'version:2@1.17.6.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_ccil_cowan_tagsoup_tagsoup': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_ccil_cowan_tagsoup_tagsoup',
        'version': 'version:2@1.2.1.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_checkerframework_checker_compat_qual': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_checkerframework_checker_compat_qual',
        'version': 'version:2@2.5.5.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_jetbrains_kotlin_kotlin_android_extensions_runtime': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_jetbrains_kotlin_kotlin_android_extensions_runtime',
        'version': 'version:2@1.9.22.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_jetbrains_kotlin_kotlin_parcelize_runtime': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_jetbrains_kotlin_kotlin_parcelize_runtime',
        'version': 'version:2@1.9.22.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_jsoup_jsoup': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_jsoup_jsoup',
        'version': 'version:2@1.15.1.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_mockito_mockito_android': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_mockito_mockito_android',
        'version': 'version:2@5.19.0.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_mockito_mockito_core': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_mockito_mockito_core',
        'version': 'version:2@5.19.0.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_mockito_mockito_subclass': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_mockito_mockito_subclass',
        'version': 'version:2@5.19.0.cr2',
      },
    ],
  },
  'third_party/android_deps/cipd/libs/org_objenesis_objenesis': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_deps/libs/org_objenesis_objenesis',
        'version': 'version:2@3.3.cr2',
      },
    ],
  },
  'third_party/android_sdk/public': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_sdk/public/build-tools/37.0.0',
        'version': 'febJrTgiK9s1ANoUlc4Orn3--zs9GjGCj2vQc8g7OaMC',
      },
      {
        'package': 'chromium/third_party/android_sdk/public/emulator',
        'version': '9lGp8nTUCRRWGMnI_96HcKfzjnxEJKUcfvfwmA3wXNkC',
      },
      {
        'package': 'chromium/third_party/android_sdk/public/platform-tools',
        'version': 'qTD9QdBlBf3dyHsN1lJ0RH6AhHxR42Hmg2Ih-Vj4zIEC',
      },
      {
        'package': 'chromium/third_party/android_sdk/public/platforms/android-37.0',
        'version': 'WhtP32Q46ZHdTmgCgdauM3ws_H9iPoGKEZ_cPggcQ6wC',
      },
      {
        'package': 'chromium/third_party/android_sdk/public/cmdline-tools/linux',
        'version': 'LZa8CWNVWS6UUQgQ7IJdFCqRV1Bmx2-alTNqEDJpJkcC',
      },
    ],
  },
  'third_party/android_toolchain/ndk': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/android_toolchain/android_toolchain',
        'version': 'version:2@30.0.14608247',
      },
    ],
  },
  'third_party/androidx/cipd': {
    'condition': 'checkout_android and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/androidx',
        'version': 'xi2oatapY83vUaMbIWuQxcs2w7cMtXo_u50-A4uHR9QC',
      },
    ],
  },
  'third_party/google-java-format/cipd': {
    'condition': '(checkout_android or checkout_linux) and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/google-java-format',
        'version': 'vwy9yNEcAztEM-pQboJifH7_IPdxc5LkhQZMp2XKQ-UC',
      },
    ],
  },
  'third_party/jdk/current': {
    'condition': '(checkout_android or checkout_linux) and non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/jdk/linux-amd64',
        'version': '2iiuF-nKDH3moTImx2op4WTRetbfhzKoZhH7Xo44zGsC',
      },
    ],
  },
  'third_party/jdk11': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/jdk',
        'version': 'egbcSHbmF1XZQbKxp_PQiGLFWlQK65krTGqQE-Bj4j8C',
      },
    ],
  },
  'third_party/kotlin_stdlib/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/kotlin_stdlib',
        'version': 'cTYO1gxuCT6ok8QSFOCsbUXPc1dy8e838Vd-Aq42DX4C',
      },
    ],
  },
  'third_party/kotlinc/current': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/kotlinc',
        'version': 'GQJjPIcKifBFWGV68qpA67HdtG4Ts-v_bpHQh_nF2j4C',
      },
    ],
  },
  'third_party/ninja': {
    'condition': 'non_git_source',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'infra/3pp/tools/ninja/${{platform}}',
        'version': 'version:3@1.12.1.chromium.4',
      },
    ],
  },
  'third_party/r8/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/r8',
        'version': 'BC3yuGExiVpg_8gtnDtXgqUo9Yb2Y_KHqkWIaIN9gIEC',
      },
    ],
  },
  'third_party/r8/d8/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/r8',
        'version': 'gMwveq_LnehCeSZEonepIWsOA4AQCY0z6zQrFsI0P68C',
      },
    ],
  },
  'third_party/turbine/cipd': {
    'condition': 'checkout_android',
    'dep_type': 'cipd',
    'packages': [
      {
        'package': 'chromium/third_party/turbine',
        'version': '9pAO6LD2S0p37VoPfLUNuOu25gZQTy4Ko9c5-RisLogC',
      },
    ],
  },
}

recursedeps = [
  'buildtools',
  'third_party/instrumented_libs',
]

hooks = [
  {
    'action': [
      'python3',
      'build/linux/sysroot_scripts/install-sysroot.py',
      '--arch=amd64',
    ],
    'condition': 'host_os == "linux"',
    'name': 'install_linux_sysroot',
    'pattern': '.',
  },
]
