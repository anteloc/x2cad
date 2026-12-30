# SURFACE

> AutoCAD 2012 DXF Reference, Chapter 6 "ENTITIES Section"; PDF pages 141-146 (printed pages 133-138).

<!-- PDF page 141 (printed 133) -->

             Surface entity definitions consist of group codes that are common to all surface
             types, followed by codes specific to the type.

Common Surface group codes
Group code     Description

100            Subclass marker (AcDbModelerGeometry)

70             Modeler format version number (currently = 1)

1              Proprietary data (multiple lines < 255 characters each)

3              Additional lines of proprietary data (if previous group 1 string is greater than 255 characters)
               (optional)

100            Subclass markar (AcDbSurface)

71             Number of U isolines

72             Number of V isolines

### Extruded Surface

             The following group codes apply to extruded surfaces. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Extruded Surface group codes
Group code     Description

100            Subclass markar (AcDbExtrudedSurface)

90             Class ID

90             Size of binary data

310            Binary data

10, 20, 30     Sweep vector
<!-- PDF page 142 (printed 134) -->

Extruded Surface group codes
Group code    Description

40            Transform matrix of extruded entity (16 reals; row major format; default = identity matrix)

42            Draft angle (in radians)

43            Draft start distance

44            Draft end distance

45            Twist angle

48            Scale factor

49            Align angle (in radians)

46            Transform matrix of sweep entity (16 reals; row major format; default = identity matrix)

47            Transform matrix of path entity (16 reals; row major format; default = identity matrix)

290           Solid flag

70            Sweep alignment option
              0 = No alignment
              1 = Align sweep entity to path
              2 = Translate sweep entity to path
              3 = Translate path to sweep entity

292           Align start flag

293           Bank flag

294           Base point set flag

295           Sweep entity transform computed flag

296           Path entity transform computed flag

11, 21, 31    Reference vector for controlling twist
<!-- PDF page 143 (printed 135) -->

### Lofted Surface

             The following group codes apply to lofted surfaces. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Lofted Surface group codes
Group code    Description

100           Subclass marker (AcDbLoftedSurface)

40            Transform matrix of loft entity (16 reals; row major format; default = identity matrix)

              Entity data for cross sections

              Entity data for guide curves

              Entity data for path curves

70            Plane normal lofting type

41            Start draft angle (in radians)

42            End draft angle (in radians)

43            Start draft magnitude

44            End draft magnitude

290           Arc length parametrization flag

291           No twist flag

292           Align direction flag

293           Create simple surfaces flag

294           Create closed surface flag

295           Solid flag

296           Create ruled surface flag
<!-- PDF page 144 (printed 136) -->

Lofted Surface group codes
Group code     Description

297            Virtual guide flag

### Revolved Surface

             The following group codes apply to revolved surfaces. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Revolved Surface group codes
Group code     Description

100            Subclass markar (AcDbRevolvedSurface)

90             ID of revolve entity

90             Size of binary data

310            Binary data

10, 20, 30     Axis point

11, 21, 31     Axis vector

40             Revolve angle (in radians)

41             Start angle (in radians)

42             Transform matrix of revolved entity (16 reals; row major format; default = identity matrix)

43             Draft angle (in radians)

44             Start draft distance

45             End draft distance

46             Twist angle (in radians)

290            Solid flag
<!-- PDF page 145 (printed 137) -->

Revolved Surface group codes
Group code    Description

291           Close to axis flag

### Swept Surface

             The following group codes apply to swept surfaces. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Swept Surface group codes
Group code    Description

100           Subclass markar (AcDbSweptSurface)

90            ID of sweep entity

90            Size of binary data

310           Binary data

90            ID of path entity

90            Size of binary data

310           Proprietary data

40            Transform matrix of sweep entity (16 reals; row major format; default = identity matrix)

41            Transform matrix of path entity (16 reals; row major format; default = identity matrix)

42            Draft angle (in radians)

43            Draft start distance

44            Draft end distance

45            Twist angle

48            Scale factor
<!-- PDF page 146 (printed 138) -->

Swept Surface group codes
Group code    Description

49            Align angle (in radians)

46            Transform matrix of sweep entity (16 reals; row major format; default = identity matrix)

47            Transform matrix of path entity (16 reals; row major format; default = identity matrix)

290           Solid flag

70            Sweep alignment option
              0 = No alignment
              1 = Align sweep entity to path
              2 = Translate sweep entity to path
              3 = Translate path to sweep entity

292           Align start flag

293           Bank flag

294           Base point set flag

295           Sweep entity transform computed flag

296           Path entity transform computed flag

11, 21, 31    Reference vector for controlling twist
