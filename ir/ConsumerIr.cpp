/*
 * Copyright (C) 2016 The Android Open Source Project
 * Copyright (C) 2026 The LineageOS Project
 *
 * SPDX-License-Identifier: Apache-2.0
 */

#define LOG_TAG "ConsumerIrService.wayne"

#include "ConsumerIr.h"

#include <android-base/logging.h>
#include <hardware/hardware.h>
#include <unistd.h>

#include <string>
#include <vector>

namespace aidl::android::hardware::ir {

ConsumerIr::ConsumerIr() : mDevice(nullptr) {
    const hw_module_t* hw_module = nullptr;
    int ret = 0;

    const std::string name = "spi";
    const std::string device_path = "/dev/spidev7.1";

    if (access(device_path.c_str(), F_OK) == -1) {
        LOG(FATAL) << "Device path " << device_path << " does not exist";
    }

    ret = hw_get_module_by_class(CONSUMERIR_HARDWARE_MODULE_ID, name.c_str(), &hw_module);
    if (ret != 0) {
        LOG(FATAL) << "hw_get_module " CONSUMERIR_HARDWARE_MODULE_ID " (class "
                   << name << ") failed: " << ret;
    }

    ret = hw_module->methods->open(hw_module, CONSUMERIR_TRANSMITTER,
                                   reinterpret_cast<hw_device_t**>(&mDevice));
    if (ret < 0 || mDevice == nullptr) {
        LOG(FATAL) << "Can't open consumer IR transmitter (class " << name
                   << "), error: " << ret;
    }
}

ConsumerIr::~ConsumerIr() {
    if (mDevice != nullptr) {
        mDevice->common.close(reinterpret_cast<hw_device_t*>(mDevice));
        mDevice = nullptr;
    }
}

::ndk::ScopedAStatus ConsumerIr::getCarrierFreqs(
        std::vector<ConsumerIrFreqRange>* _aidl_return) {
    if (mDevice == nullptr) {
        return ::ndk::ScopedAStatus::fromExceptionCode(EX_ILLEGAL_STATE);
    }

    int32_t len = mDevice->get_num_carrier_freqs(mDevice);
    if (len < 0) {
        _aidl_return->clear();
        return ::ndk::ScopedAStatus::fromServiceSpecificError(len);
    }

    std::vector<consumerir_freq_range_t> rangeAr(static_cast<size_t>(len));
    if (mDevice->get_carrier_freqs(mDevice, len, rangeAr.data()) < 0) {
        _aidl_return->clear();
        return ::ndk::ScopedAStatus::fromServiceSpecificError(-1);
    }

    _aidl_return->resize(static_cast<size_t>(len));
    for (int32_t i = 0; i < len; i++) {
        (*_aidl_return)[i].minHz = static_cast<int32_t>(rangeAr[i].min);
        (*_aidl_return)[i].maxHz = static_cast<int32_t>(rangeAr[i].max);
    }

    return ::ndk::ScopedAStatus::ok();
}

::ndk::ScopedAStatus ConsumerIr::transmit(int32_t in_carrierFreqHz,
                                          const std::vector<int32_t>& in_pattern) {
    if (mDevice == nullptr) {
        return ::ndk::ScopedAStatus::fromExceptionCode(EX_ILLEGAL_STATE);
    }
    if (in_carrierFreqHz <= 0) {
        return ::ndk::ScopedAStatus::fromExceptionCode(EX_UNSUPPORTED_OPERATION);
    }
    int ret = mDevice->transmit(mDevice, in_carrierFreqHz, in_pattern.data(), in_pattern.size());
    if (ret != 0) {
        return ::ndk::ScopedAStatus::fromServiceSpecificError(ret);
    }
    return ::ndk::ScopedAStatus::ok();
}

}  // namespace aidl::android::hardware::ir
