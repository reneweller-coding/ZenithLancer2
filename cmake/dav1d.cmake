# dav1d (VideoLAN's AV1 decoder, BSD-2-Clause) for the films: fetched at configure time like raylib and built here
# without meson, as plain C (no assembly), 8 bit only. The films are 1216 x 704 at 25 fps; plain C decodes them with
# room to spare on the Steam Deck. The library's own build would add meson, ninja and nasm to every machine.

FetchContent_Declare( dav1d
    URL https://github.com/videolan/dav1d/archive/refs/tags/1.5.1.tar.gz
    ${ZENITH_EXTRACT_TIMESTAMP} )
FetchContent_GetProperties( dav1d )
if( NOT dav1d_POPULATED )
    FetchContent_Populate( dav1d )
endif()

set( DAV1D_SRC ${dav1d_SOURCE_DIR} )
set( DAV1D_GEN ${CMAKE_BINARY_DIR}/dav1d_gen )
file( MAKE_DIRECTORY ${DAV1D_GEN} )

# config.h: what meson would have found, for the two systems the game is built on.
set( _cfg "/* written by cmake/dav1d.cmake */\n" )
foreach( _a ARCH_AARCH64 ARCH_ARM ARCH_LOONGARCH ARCH_LOONGARCH32 ARCH_LOONGARCH64 ARCH_PPC64LE ARCH_RISCV ARCH_RV32
         ARCH_RV64 ARCH_X86 ARCH_X86_32 ARCH_X86_64 HAVE_ASM CONFIG_16BPC CONFIG_MACOS_KPERF ENDIANNESS_BIG TRIM_DSP_FUNCTIONS
         HAVE_AS_FUNC HAVE_AS_ARCH_DIRECTIVE HAVE_GETAUXVAL HAVE_ELF_AUX_INFO HAVE_PTHREAD_NP_H HAVE_PTHREAD_GETAFFINITY_NP
         HAVE_PTHREAD_SETAFFINITY_NP HAVE_PTHREAD_SETNAME_NP HAVE_PTHREAD_SET_NAME_NP HAVE_DLSYM )
    string( APPEND _cfg "#define ${_a} 0\n" )
endforeach()
string( APPEND _cfg "#define CONFIG_8BPC 1\n#define CONFIG_LOG 1\n#define HAVE_SYS_TYPES_H 1\n" )
if( WIN32 )
    string( APPEND _cfg "#define HAVE_IO_H 1\n#define HAVE_UNISTD_H 0\n#define HAVE_CLOCK_GETTIME 0\n#define HAVE_POSIX_MEMALIGN 0\n"
                        "#define HAVE_MEMALIGN 0\n#define HAVE_ALIGNED_ALLOC 0\n#define HAVE_C11_GENERIC 0\n"
                        "#define _WIN32_WINNT 0x0601\n#define UNICODE 1\n#define _UNICODE 1\n#define _CRT_DECLARE_NONSTDC_NAMES 1\n" )
else()
    # (macOS has no memalign; dav1d takes posix_memalign first anyway.)
    set( _memalign 1 )
    if( APPLE )
        set( _memalign 0 )
    endif()
    string( APPEND _cfg "#define HAVE_IO_H 0\n#define HAVE_UNISTD_H 1\n#define HAVE_CLOCK_GETTIME 1\n#define HAVE_POSIX_MEMALIGN 1\n"
                        "#define HAVE_MEMALIGN ${_memalign}\n#define HAVE_ALIGNED_ALLOC 1\n#define HAVE_C11_GENERIC 1\n" )
endif()
file( WRITE ${DAV1D_GEN}/config.h "${_cfg}" )
file( WRITE ${DAV1D_GEN}/vcs_version.h "#define DAV1D_VERSION \"1.5.1\"\n" )

set( _dav1d_sources cdf.c cpu.c ctx.c data.c decode.c dequant_tables.c getbits.c intra_edge.c itx_1d.c lf_mask.c lib.c
     log.c mem.c msac.c obu.c pal.c picture.c qm.c ref.c refmvs.c scan.c tables.c thread_task.c warpmv.c wedge.c )
set( _dav1d_tmpl cdef_apply_tmpl.c cdef_tmpl.c fg_apply_tmpl.c filmgrain_tmpl.c ipred_prepare_tmpl.c ipred_tmpl.c itx_tmpl.c
     lf_apply_tmpl.c loopfilter_tmpl.c looprestoration_tmpl.c lr_apply_tmpl.c mc_tmpl.c recon_tmpl.c )
list( TRANSFORM _dav1d_sources PREPEND ${DAV1D_SRC}/src/ )
list( TRANSFORM _dav1d_tmpl PREPEND ${DAV1D_SRC}/src/ )
if( WIN32 )
    list( APPEND _dav1d_sources ${DAV1D_SRC}/src/win32/thread.c )
endif()

set( _dav1d_inc ${DAV1D_GEN} ${DAV1D_SRC} ${DAV1D_SRC}/include ${DAV1D_SRC}/include/dav1d )
if( MSVC )
    # MSVC 14.52's preprocessor stops at __has_include_next even behind a false defined(__clang__): the header goes
    # into the generated folder, first on the path, without that line's question.
    file( READ ${DAV1D_SRC}/include/compat/msvc/stdatomic.h _atomic )
    string( REPLACE "defined(__clang__) && __has_include_next(<stdatomic.h>)" "0" _atomic "${_atomic}" )
    file( WRITE ${DAV1D_GEN}/stdatomic.h "${_atomic}" )
    list( APPEND _dav1d_inc ${DAV1D_SRC}/include/compat/msvc )
endif()

add_library( dav1d_bd8 OBJECT ${_dav1d_tmpl} )
target_compile_definitions( dav1d_bd8 PRIVATE BITDEPTH=8 )
add_library( dav1d STATIC ${_dav1d_sources} $<TARGET_OBJECTS:dav1d_bd8> )
foreach( _t dav1d_bd8 dav1d )
    target_include_directories( ${_t} PRIVATE ${_dav1d_inc} )
    set_target_properties( ${_t} PROPERTIES C_STANDARD 11 POSITION_INDEPENDENT_CODE ON )
    if( MSVC )
        target_compile_options( ${_t} PRIVATE /W0 /utf-8 )
        target_compile_definitions( ${_t} PRIVATE _CRT_SECURE_NO_WARNINGS )
    else()
        target_compile_options( ${_t} PRIVATE -w -fvisibility=hidden -O2 )
        target_compile_definitions( ${_t} PRIVATE _GNU_SOURCE )
    endif()
endforeach()
target_include_directories( dav1d INTERFACE ${DAV1D_SRC}/include )
if( NOT WIN32 )
    find_package( Threads REQUIRED )
    target_link_libraries( dav1d PUBLIC Threads::Threads )
endif()
