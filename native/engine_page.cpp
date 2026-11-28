#include <stdint.h>
#include <new>

#if !defined(__QNXNTO__) || !defined(__i386__)
#error The ID4 HMI plugin requires 32-bit QNX on x86.
#endif

// Declarations for the original NBT's AppFramework and CoreFramework ABI.
namespace bmw {
class IDispatcher;
class Bundle;
class IPluginApp;

template <class Char> class BasicString {
public:
    BasicString(const Char*);
    BasicString(const BasicString&);
    ~BasicString();

private:
    Char* data_;
};

class PluginApp {
public:
    PluginApp(IDispatcher&, BasicString<char>, const Bundle&, const Bundle&);
    ~PluginApp();

private:
    // Aligned reserve for the opaque framework instance, not a field map.
    uint32_t reserve_[1024];
};
}

namespace {
bmw::IPluginApp* create_page(bmw::IDispatcher& dispatcher, const char* name,
                            const bmw::Bundle& parameters, const bmw::Bundle& config)
{
    return reinterpret_cast<bmw::IPluginApp*>(new bmw::PluginApp(
        dispatcher, bmw::BasicString<char>(name), parameters, config));
}

void destroy_page(bmw::IPluginApp* page)
{
    delete reinterpret_cast<bmw::PluginApp*>(page);
}

struct PluginInfo {
    uint16_t major;
    uint16_t minor;
    const char* name;
    const char* vendor;
    bmw::IPluginApp* (*create)(bmw::IDispatcher&, const char*, const bmw::Bundle&, const bmw::Bundle&);
    void (*destroy)(bmw::IPluginApp*);
};

typedef char ExpectOriginalPluginInfoABI[sizeof(PluginInfo) == 20 ? 1 : -1];
}

extern "C" {
PluginInfo pluginAppInfo = {1, 0, "NbtEngineGauges", "NBT Gauges", create_page, destroy_page};
}
