# Building texpack

To build, you need a C++17 compiler, a `stb_image.h` header, and libsquish. Specify in `STB_INCLUDE` and `SQUISH_INCLUDE` directories with `stb_image.h` and `squish.h`, and in `SQUISH_LIB` - the full path to the corresponding library, for example `libsquish.a`. From the catalog with `texpack.cpp` run

```sh
c++ -std=c++17 -O2 -pthread -I"$STB_INCLUDE" -I"$SQUISH_INCLUDE" \
  texpack.cpp "$SQUISH_LIB" -o texpack
```

This command is suitable for static libsquish collected from `-DBUILD_SQUISH_WITH_OPENMP=OFF`. If libsquish is assembled by GCC with OpenMP, add `-fopenmp` to the link command.

The finished binary can also be transmitted directly to the instrument. Packer accepts PNG input and DDS output directories in this order.

```sh
./texpack input-png-dir output-dds-dir
```
