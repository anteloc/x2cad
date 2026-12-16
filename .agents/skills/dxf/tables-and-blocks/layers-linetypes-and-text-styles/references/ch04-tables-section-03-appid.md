# APPID

> AutoCAD 2012 DXF Reference, Chapter 4 "TABLES Section"; PDF pages 46-46 (printed pages 38-38).

<!-- PDF page 46 (printed 38) -->

             The following group codes apply to APPID symbol table entries. In addition
             to the group codes described here, see Common Group Codes for Symbol
             Table Entries on page 37. For information about abbreviations and formatting
             used in this table, see Formatting Conventions in This Reference on page 2.

APPID group codes
Group code     Description

100            Subclass marker (AcDbRegAppTableRecord)

2              User-supplied (or application-supplied) application name (for extended data). These table
               entries maintain a set of names for all registered applications

70             Standard flag values (bit-coded values):
               16 = If set, table entry is externally dependent on an xref
               32 = If both this bit and bit 16 are set, the externally dependent xref has been successfully re-
               solved
               64 = If set, the table entry was referenced by at least one entity in the drawing the last time
               the drawing was edited. (This flag is for the benefit of AutoCAD commands. It can be ignored
               by most programs that read DXF files and need not be set by programs that write DXF files)
