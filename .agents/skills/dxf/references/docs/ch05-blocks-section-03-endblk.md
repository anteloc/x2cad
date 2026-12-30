# ENDBLK

> AutoCAD 2012 DXF Reference, Chapter 5 "BLOCKS Section"; PDF pages 67-68 (printed pages 59-60).

<!-- PDF page 67 (printed 59) -->

             The following group codes apply to endblk objects. For information about
             abbreviations and formatting used in this table, see Formatting Conventions
             in This Reference on page 2.

Endblk group codes
Group code     Description

0              Entity type (ENDBLK)
<!-- PDF page 68 (printed 60) -->

Endblk group codes
Group code      Description

5               Handle

102             Start of application-defined group “{application_name”. For example, “{ACAD_REACTORS” in-
                dicates the start of the AutoCAD persistent reactors group (optional)

application-    Codes and values within the 102 groups are application defined (optional)
defined codes

102             End of group, “}” (optional)

330             Soft-pointer ID/handle to owner object

100             Subclass marker (AcDbEntity)

8               Layer name

100             Subclass marker (AcDbBlockEnd)
