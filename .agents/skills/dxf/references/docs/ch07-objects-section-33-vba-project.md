# VBA_PROJECT

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 219-219 (printed pages 211-211).

<!-- PDF page 219 (printed 211) -->

             The following group codes are used by VBA_PROJECT objects. For information
             about abbreviations and formatting used in this table, see Formatting
             Conventions in This Reference on page 2.

VBA_PROJECT group codes
Group code    Description

0             Object name (VBA_PROJECT)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary

102           End of persistent reactors group, always “}”

330           Soft-owner ID/handle to owner object

100           Subclass marker (AcDbVbaProject)

90            Number of bytes of binary chunk data (contained in the group code 310 records that follow)

310           DXF: Binary object data (multiple entries containing VBA project data)
