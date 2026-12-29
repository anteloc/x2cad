# ACDBDICTIONARYWDFLT

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 169-170 (printed pages 161-162).

<!-- PDF page 169 (printed 161) -->

                The following group codes are used by ACDBDICTIONARYWDFLT objects. In
                addition to the group codes described here, see Common Group Codes for
<!-- PDF page 170 (printed 162) -->

             Objects on page 160. For information about abbreviations and formatting used
             in this table, see Formatting Conventions in This Reference on page 2.

ACDBDICTIONARYWDFLT group codes
Group code    Description

0             Object name (ACDBDICTIONARYWDFLT)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary

102           End of persistent reactors group, always “}”

330           Soft-owner ID/handle to owner object

100           Subclass marker (AcDbDictionary)

281           Duplicate record cloning flag (determines how to merge duplicate entries):
              0 = Not applicable
              1 = Keep existing
              2 = Use clone
              3 = <xref>$0$<name>
              4 = $0$<name>
              5 = Unmangle name

3             Entry name (one for each entry)

350           Soft-owner ID/handle to entry object (one for each entry)

100           Subclass marker (AcDbDictionaryWithDefault)

340           Hard pointer to default object ID/handle (currently only used for plot style dictionary's default
              entry, named “Normal”)
