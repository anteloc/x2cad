# WIPEOUTVARIABLES

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 219-220 (printed pages 211-212).

<!-- PDF page 219 (printed 211) -->

             The following group codes are used by WIPEOUTVARIABLES objects. In
             addition to the group codes described here, see Common Group Codes for
             Objects on page 160. For information about abbreviations and formatting used
             in this table, see Formatting Conventions in This Reference on page 2.

WIPEOUTVARIABLES group codes
Group code    Description

0             Object name (WIPEOUTVARIABLES)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”
<!-- PDF page 220 (printed 212) -->

WIPEOUTVARIABLES group codes
Group code        Description

330               Soft-pointer ID/handle to owner dictionary. For a WIPEOUTVARIABLES object, this is always the
                  ACAD_IMAGE_VARS entry of the named object dictionary

102               End of persistent reactors group; always “}”

100               Subclass marker (AcDbRasterVariables)

90                Class version 0

70                Display-image-frame flag: 0 = No frame; 1 = Display frame
