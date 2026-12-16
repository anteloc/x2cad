# Common Symbol Table Group Codes

> AutoCAD 2012 DXF Reference, Chapter 4 "TABLES Section"; PDF pages 44-46 (printed pages 36-38).

<!-- PDF page 44 (printed 36) -->

             The following table shows group codes that apply to all symbol tables. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Group codes that apply to all symbol tables
Group code     Description

-1             APP: entity name (changes each time a drawing is opened)

0              Object type (TABLE)

2              Table name

5              Handle

102            “{ACAD_XDICTIONARY” indicates the start of an extension dictionary group. This group exists
               only if persistent reactors have been attached to this object (optional)

360            Hard owner ID/handle to owner dictionary (optional)

102            End of group, “}” (optional)

330            Soft-pointer ID/handle to owner object

100            Subclass marker (AcDbSymbolTable)

70             Maximum number of entries in table
<!-- PDF page 45 (printed 37) -->

### Common Group Codes for Symbol Table Entries

                The following table shows group codes that apply to all symbol table entries.
                When you refer to the table of group codes by entity type, which lists the
                codes associated with specific entities, keep in mind that the codes shown
                here can also be present. For information about abbreviations and formatting
                used in this table, see Formatting Conventions in This Reference on page 2.

Group codes that apply to all symbol table entries
Group code        Description

-1                APP: entity name (changes each time a drawing is opened)

0                 Entity type (table name)

5                 Handle (all except DIMSTYLE)

105               Handle (DIMSTYLE table only)

102               Start of application-defined group “{application_name”. For example, “{ACAD_REACTORS” in-
                  dicates the start of the AutoCAD persistent reactors group (optional)

application-      Codes and values within the 102 groups are application defined (optional)
defined codes

102               End of group, “}” (optional)

102               “{ACAD_REACTORS” indicates the start of the AutoCAD persistent reactors group. This group
                  exists only if persistent reactors have been attached to this object (optional)

330               Soft-pointer ID/handle to owner dictionary (optional)

102               End of group, “}” (optional)

102               “{ACAD_XDICTIONARY” indicates the start of an extension dictionary group. This group exists
                  only if persistent reactors have been attached to this object (optional)

360               Hard-owner ID/handle to owner dictionary (optional)

102               End of group, “}” (optional)

330               Soft-pointer ID/handle to owner object
<!-- PDF page 46 (printed 38) -->

Group codes that apply to all symbol table entries
Group code     Description

100            Subclass marker (AcDbSymbolTableRecord)
