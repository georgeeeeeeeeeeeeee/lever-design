# The Lever look for a plug-in: LeverLook.h on the include path and the assets as JUCE binary data (namespace
# LeverAssets, header LeverAssets.h), all from this one folder. Plug-ins include this file; they never copy from it.
#
#   set(LEVER_DESIGN_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../lever-design" CACHE PATH "The shared Lever look")
#   include("${LEVER_DESIGN_DIR}/cmake/LeverDesign.cmake")
#   lever_design_assets(<Name>Assets FINISH aluminium)      # then link <Name>Assets and lever_design into the plug-in
#
# FINISH picks the material images: aluminium = the brushed plate, walnut cheeks, knob-* and the a* kit parts; graphite = the bead-blasted
# plate (sized for Scatter, 1224 x 800), rails, gknob-* (with a 36 px size).

get_filename_component(LEVER_DESIGN_ROOT "${CMAKE_CURRENT_LIST_DIR}/.." ABSOLUTE)

if(NOT TARGET lever_design)
    add_library(lever_design INTERFACE)
    target_include_directories(lever_design INTERFACE "${LEVER_DESIGN_ROOT}")
endif()

function(lever_design_assets target)
    cmake_parse_arguments(LD "" "FINISH" "" ${ARGN})
    set(A "${LEVER_DESIGN_ROOT}/assets")
    set(files
        ${A}/fonts/barlow-latin-500-normal.ttf ${A}/fonts/barlow-latin-600-normal.ttf
        ${A}/fonts/barlow-condensed-latin-500-normal.ttf ${A}/fonts/barlow-condensed-latin-600-normal.ttf
        ${A}/fonts/ibm-plex-mono-latin-400-normal.ttf ${A}/fonts/ibm-plex-mono-latin-500-normal.ttf
        ${A}/aperture.svg)
    if(LD_FINISH STREQUAL "aluminium")
        list(APPEND files ${A}/ui/plate-alu@2x.png ${A}/ui/walnut-left@2x.png ${A}/ui/walnut-right@2x.png
            ${A}/ui/knob-72@2x.png ${A}/ui/knob-56@2x.png ${A}/ui/knob-44@2x.png)
        # the kit cut into the brushed plate (render/kit/export_assets.py alu; LeverLook Kit with Finish::Aluminium)
        list(APPEND files ${A}/ui/akey-up@2x.png ${A}/ui/akey-down@2x.png ${A}/ui/adisplay@2x.png
            ${A}/ui/aslot@2x.png ${A}/ui/athumb@2x.png
            ${A}/ui/ascrew-0@2x.png ${A}/ui/ascrew-1@2x.png ${A}/ui/ascrew-2@2x.png ${A}/ui/ascrew-3@2x.png)
        file(GLOB screens ${A}/ui/ascreen-*@2x.png)
        list(APPEND files ${screens})
        foreach(h 24 26 28 30)
            list(APPEND files ${A}/ui/atrack-${h}@2x.png ${A}/ui/aslider-${h}@2x.png)
        endforeach()
    elseif(LD_FINISH STREQUAL "graphite")
        list(APPEND files ${A}/ui/plate-graphite@2x.png ${A}/ui/rail-left@2x.png ${A}/ui/rail-right@2x.png
            ${A}/ui/gknob-72@2x.png ${A}/ui/gknob-56@2x.png ${A}/ui/gknob-44@2x.png ${A}/ui/gknob-36@2x.png
            ${A}/ui/gkey-up@2x.png ${A}/ui/gkey-down@2x.png ${A}/ui/glamp-off@2x.png ${A}/ui/glamp-on@2x.png)
        list(APPEND files ${A}/ui/gdisplay@2x.png ${A}/ui/gslot@2x.png ${A}/ui/gthumb@2x.png)
        file(GLOB screens ${A}/ui/gscreen-*@2x.png)   # screen wells rendered at each plug-in's sizes (LeverLook Kit::screen)
        list(APPEND files ${screens})
        foreach(h 24 26 28 30)   # the kit's switch, by height (LeverLook Kit)
            list(APPEND files ${A}/ui/gtrack-${h}@2x.png ${A}/ui/gslider-${h}@2x.png)
        endforeach()
    else()
        message(FATAL_ERROR "lever_design_assets: FINISH must be aluminium or graphite")
    endif()
    juce_add_binary_data(${target} HEADER_NAME LeverAssets.h NAMESPACE LeverAssets SOURCES ${files})
    set_target_properties(${target} PROPERTIES POSITION_INDEPENDENT_CODE ON)
endfunction()
