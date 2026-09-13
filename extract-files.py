#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/xiaomi/wayne',
    'hardware/qcom-caf/sdm660',
    'hardware/qcom-caf/wlan',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/display',
    'vendor/qcom/opensource/dataservices',
    'vendor/qcom/perf',
]


def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'com.qualcomm.qti.dpm.api@1.0',
        'com.qualcomm.qti.imscmservice@1.0',
        'com.qualcomm.qti.uceservice@2.0',
        'com.qualcomm.qti.uceservice@2.1',
        'com.qualcomm.qti.uceservice@2.2',
        'com.qualcomm.qti.uceservice@2.3',
        'libmmosal',
        'vendor.qti.hardware.data.cne.internal.api@1.0',
        'vendor.qti.hardware.data.cne.internal.constants@1.0',
        'vendor.qti.hardware.data.cne.internal.server@1.0',
        'vendor.qti.hardware.data.connection@1.0',
        'vendor.qti.hardware.data.connection@1.1',
        'vendor.qti.hardware.data.dynamicdds@1.0',
        'vendor.qti.hardware.data.iwlan@1.0',
        'vendor.qti.hardware.data.latency@1.0',
        'vendor.qti.hardware.data.qmi@1.0',
        'vendor.qti.ims.callcapability@1.0',
        'vendor.qti.ims.callinfo@1.0',
        'vendor.qti.ims.factory@1.0',
        'vendor.qti.hardware.mwqemadapter@1.0',
        'vendor.qti.ims.rcsconfig@1.0',
        'vendor.qti.ims.rcsconfig@2.0',
        'vendor.qti.imsrtpservice@3.0',
    ): lib_fixup_vendor_suffix,
}

_displayservice_ping = (
    b'_ZN7lineage10frameworks14displayservice4V1_014IEventCallback4pingEv'
)
_displayservice_unresolved = (
    rb'_ZN7lineage10frameworks14displayservice4V1_01[45]I[A-Za-z0-9_]*'
    rb'(?:linkToDeath|unlinkToDeath|getDebugInfo|getHashChain|'
    rb'interfaceChain|interfaceDescriptor|5debug|registerForNotifications)'
    rb'[A-Za-z0-9_]*'
)

blob_fixups: blob_fixups_user_type = {
    'vendor/lib/hw/camera.sdm660.so': blob_fixup()
        .replace_needed(
            'android.frameworks.displayservice@1.0.so',
            'lineage.frameworks.displayservice@1.0.so',
        )
        .binary_regex_replace(
            b'7android10frameworks14displayservice',
            b'7lineage10frameworks14displayservice',
        )
        .binary_regex_replace(
            _displayservice_unresolved,
            lambda m: _displayservice_ping.ljust(len(m.group(0)), b'\x00'),
        )
        .binary_regex_replace(
            b'\xc1\x68\xd0\xe9\x0d\x20\xcd\xe9\x03\x20',
            b'\xc1\x68\xd0\xe9\x12\x20\xcd\xe9\x03\x20',
        )
        .binary_regex_replace(
            b'\xdb\xf8\x00\x10\x08\x9a\x49\x6b\xc6\xe9\x04\x21',
            b'\xdb\xf8\x00\x10\x08\x9a\x89\x6c\xc6\xe9\x04\x21',
        )
        .remove_needed('libhidltransport.so'),
    ('vendor/lib/libmmcamera2_stats_modules.so', 'vendor/lib/libvidhance_gyro.so', 'vendor/lib64/hw/fingerprint.fpc.default.so'): blob_fixup()
        .remove_needed('libhidltransport.so'),
    'vendor/lib/libMiWatermark.so': blob_fixup()
        .add_needed('libpiex_shim.so'),
    'vendor/lib/libmmcamera_faceproc.so': blob_fixup()
        .clear_symbol_version('__aeabi_memcpy')
        .clear_symbol_version('__aeabi_memset')
        .clear_symbol_version('__gnu_Unwind_Find_exidx'),
    ('system_ext/lib64/lib-imscamera.so', 'system_ext/lib64/lib-imsvideocodec.so'): blob_fixup()
        .add_needed('libgui_shim.so'),
    'vendor/bin/mlipayd@1.1': blob_fixup()
        .remove_needed('vendor.xiaomi.hardware.mtdservice@1.0.so')
        .remove_needed('libhidltransport.so'),
    ('vendor/lib64/libmlipay.so', 'vendor/lib64/libmlipay@1.1.so'): blob_fixup()
        .remove_needed('vendor.xiaomi.hardware.mtdservice@1.0.so')
        .remove_needed('libhidltransport.so')
        .binary_regex_replace(b'/system/etc/firmware', b'/vendor/firmware'),
    ('vendor/lib64/vendor.xiaomi.hardware.mlipay@1.1.so', 'vendor/lib64/vendor.xiaomi.hardware.mlipay@1.0.so', 'vendor/lib64/libvendor.goodix.hardware.fingerprint@1.0.so', 'vendor/lib64/com.fingerprints.extension@1.0.so'): blob_fixup()
        .replace_needed('libhidlbase.so', 'libhidlbase-v32.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so'),
    ('vendor/bin/hw/android.hardware.gatekeeper@1.0-service-qti', 'vendor/bin/hw/android.hardware.keymaster@3.0-service-qti', 'vendor/lib/hw/android.hardware.gatekeeper@1.0-impl-qti.so', 'vendor/lib/hw/android.hardware.keymaster@3.0-impl-qti.so', 'vendor/lib64/hw/android.hardware.gatekeeper@1.0-impl-qti.so', 'vendor/lib64/hw/android.hardware.keymaster@3.0-impl-qti.so', 'vendor/lib64/hw/vendor.qti.hardware.soter@1.0-impl.so', 'vendor/lib64/libvendor.goodix.hardware.fingerprint@1.0-service.so'): blob_fixup()
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so'),
    'vendor/bin/mm-pp-dpps': blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2_1.so')
        .remove_needed('libhidltransport.so'),
}  # fmt: skip

module = ExtractUtilsModule(
    'wayne',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
