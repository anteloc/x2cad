# CLASSES Section Group Codes

> AutoCAD 2012 DXF Reference, Chapter 3 "CLASSES Section"; PDF pages 39-42 (printed pages 31-34).

<!-- PDF page 39 (printed 31) -->

             Each entry in the CLASSES section contains the groups described in the following
             table.

             CLASSES section group codes
             Group code Description

             0             Record type (CLASS). Identifies beginning of a CLASS record

             1             Class DXF record name; always unique

             2             C++ class name. Used to bind with software that defines object class
                           behavior; always unique

             3             Application name. Posted in Alert box when a class definition listed in
                           this section is not currently loaded

             90            Proxy capabilities flag. Bit-coded value that indicates the capabilities of
                           this object as a proxy:
                           0 = No operations allowed (0)
                           1 = Erase allowed (0x1)
                           2 = Transform allowed (0x2)
                           4 = Color change allowed (0x4)
                           8 = Layer change allowed (0x8)

                                                                                                         31
<!-- PDF page 40 (printed 32) -->

           CLASSES section group codes
           Group code Description
                         16 = Linetype change allowed (0x10)
                         32 = Linetype scale change allowed (0x20)
                         64 = Visibility change allowed (0x40)
                         128 = Cloning allowed (0x80)
                         256 = Lineweight change allowed (0x100)
                         512 = Plot Style Name change allowed (0x200)
                         895 = All operations except cloning allowed (0x37F)
                         1023 = All operations allowed (0x3FF)
                         1024 = Disables proxy warning dialog (0x400)
                         32768 = R13 format proxy (0x8000)

           91            Instance count for a custom class

           280           Was-a-proxy flag. Set to 1 if class was not loaded when this DXF file was
                         created, and 0 otherwise

           281           Is-an-entity flag. Set to 1 if class was derived from the AcDbEntity class
                         and can reside in the BLOCKS or ENTITIES section. If 0, instances may
                         appear only in the OBJECTS section

### Default Class Values

                     ®
           AutoCAD registers the classes listed in the following table. (This may not be
           a complete list of the classes found in a DXF file. It depends on the applications
           currently in use by AutoCAD.)

           Default class values
           DXF record name               C++ class name                       Code Code Code
           code 1                        code 2                               90   280 281

           ACDBDICTIONARYWDFLT           AcDbDictionaryWithDefault            0       0       0

           ACDBPLACEHOLDER               AcDbPlaceHolder                      0       0       0

           ARCALIGNEDTEXT                AcDbArcAlignedText                   0       0       1

           DICTIONARYVAR                 AcDbDictionaryVar                    0       0       0

           HATCH                         AcDbHatch                            0       0       1
<!-- PDF page 41 (printed 33) -->

Default class values
DXF record name        C++ class name                Code Code Code
code 1                 code 2                        90   280 281

IDBUFFER               AcDbIdBuffer                  0     0     0

IMAGE                  AcDbRasterImage               127   0     1

IMAGEDEF               AcDbRasterImageDef            0     0     0

IMAGEDEF_REACTOR       AcDbRasterImageDefReactor     1     0     0

LAYER_INDEX            AcDbLayerIndex                0     0     0

LAYOUT                 AcDbLayout                    0     0     0

LWPOLYLINE             AcDbPolyline                  0     0     1

OBJECT_PTR             CAseDLPNTableRecord           1     0     0

OLE2FRAME              AcDbOle2Frame                 0     0     1

PLOTSETTINGS           AcDbPlotSettings              0     0     0

RASTERVARIABLES        AcDbRasterVariables           0     0     0

RTEXT                  RText                         0     0     1

SORTENTSTABLE          AcDbSortentsTable             0     0     0

SPATIAL_INDEX          AcDbSpatialIndex              0     0     0

SPATIAL_FILTER         AcDbSpatialFilter             0     0     0

WIPEOUT                AcDbWipeout                   127   0     1

WIPEOUTVARIABLES       AcDbWipeoutVariables          0     0     0
<!-- PDF page 42 (printed 34) -->

34
