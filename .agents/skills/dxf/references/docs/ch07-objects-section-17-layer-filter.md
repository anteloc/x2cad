# LAYER_FILTER

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 183-184 (printed pages 175-176).

<!-- PDF page 183 (printed 175) -->

     The following group codes are used by LAYER_FILTER objects. In addition to
     the group codes described here, see Common Group Codes for Objects on
<!-- PDF page 184 (printed 176) -->

             page 160. For information about abbreviations and formatting used in this
             table, see Formatting Conventions in This Reference on page 2.

             LAYER_FILTER group codes
             Group code          Description

             0                   Object name (LAYER_FILTER)

             5                   Handle

             102                 Start of persistent reactors group; always “{ACAD_REACTORS”

             330                 Soft-pointer ID/handle to owner dictionary

             102                 End of persistent reactors group, always “}”

             100                 Subclass marker (AcDbFilter)

             100                 Subclass marker (AcDbLayerFilter)

             8                   Layer name (multiple entries may exist)
