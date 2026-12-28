cmake_minimum_required(VERSION 3.22)
project(BerylliumIcons LANGUAGES CXX)
find_package(Qt6 6.7 REQUIRED COMPONENTS Gui)
add_executable(icons-preview preview.cpp)
target_compile_features(icons-preview PRIVATE cxx_std_20)
target_link_libraries(icons-preview PRIVATE Qt6::Gui)

enable_testing()
add_test(NAME application-icons COMMAND icons-preview
    "${CMAKE_CURRENT_SOURCE_DIR}/../../icons" "${CMAKE_CURRENT_BINARY_DIR}/apps-preview.png")
set_tests_properties(application-icons PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen;QT_SCALE_FACTOR=1")

add_executable(tray-preview tray.cpp)
target_compile_features(tray-preview PRIVATE cxx_std_20)
target_link_libraries(tray-preview PRIVATE Qt6::Gui)
add_test(NAME tray-icons COMMAND tray-preview
    "${CMAKE_CURRENT_SOURCE_DIR}/../../icons" "${CMAKE_CURRENT_BINARY_DIR}/tray-preview.png")
set_tests_properties(tray-icons PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen;QT_SCALE_FACTOR=1")
