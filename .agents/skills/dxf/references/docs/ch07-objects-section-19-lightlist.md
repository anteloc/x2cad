# LIGHTLIST

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 187-187 (printed pages 179-179).

<!-- PDF page 187 (printed 179) -->

             The following group codes are used by LIGHTLIST objects. In addition to the
             group codes described here, see Common Group Codes for Objects on page
             160. For information about abbreviations and formatting used in this table,
             see Formatting Conventions in This Reference on page 2.

LIGHTLIST group codes
Group code    Description

0             Object name (LIGHTLIST)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary. For LIGHTLIST objects, this is always the ACAD_LIGHT
              entry of the named object dictionary

102           End of persistent reactors group, always “}”

330           Soft-pointer ID/handle to owner object

100           Subclass marker (AcDbLightList)

90            Version number

90            Number of lights

5             Light handle (one for each light)

1             Light name (one for each light)
