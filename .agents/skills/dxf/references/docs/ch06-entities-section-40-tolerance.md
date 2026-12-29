# TOLERANCE

> AutoCAD 2012 DXF Reference, Chapter 6 "ENTITIES Section"; PDF pages 154-154 (printed pages 146-146).

<!-- PDF page 154 (printed 146) -->

             The following group codes apply to tolerance entities. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Tolerance group codes
Group code     Description

100            Subclass marker (AcDbFcf)

3              Dimension style name

10             Insertion point (in WCS)
               DXF: X value; APP: 3D point

20, 30         DXF: Y and Z values of insertion point (in WCS)

1              String representing the visual representation of the tolerance

210            Extrusion direction (optional; default = 0, 0, 1)
               DXF: X value; APP: 3D vector

220, 230       DXF: Y and Z values of extrusion direction (optional)

11             X-axis direction vector (in WCS)
               DXF: X value; APP: 3D vector

21, 31         DXF: Y and Z values of X-axis direction vector (in WCS)
