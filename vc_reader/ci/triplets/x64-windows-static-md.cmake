set(VCPKG_TARGET_ARCHITECTURE x64)
set(VCPKG_CRT_LINKAGE dynamic)
set(VCPKG_LIBRARY_LINKAGE static)
# blosc and blosc2 both define blosclz_* ; two static copies cannot be linked into one DLL.
if(PORT STREQUAL "blosc2")
    set(VCPKG_LIBRARY_LINKAGE dynamic)
endif()
