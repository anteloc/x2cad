# TABLESTYLE

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 213-215 (printed pages 205-207).

<!-- PDF page 213 (printed 205) -->

             The following group codes are used by TABLESTYLE objects. In addition to
             the group codes described here, see Common Group Codes for Objects on
             page 160. For information about abbreviations and formatting used in this
             table, see Formatting Conventions in This Reference on page 2.

TABLESTYLE group codes
Group code       Description

0                Object name (TABLESTYLE)

5                Handle

102              Start of persistent reactors group; always “{ACAD_REACTORS” (The persistent reactors group
                 appears in all dictionaries except the main dictionary.)

330              Soft-pointer ID/handle to owner dictionary. For TABLESTYLE objects, this code is always the
                 ACAD_TABLESTYLE entry of the named object dictionary
<!-- PDF page 214 (printed 206) -->

TABLESTYLE group codes
Group code   Description

102          End of persistent reactors group, always “}”

100          Subclass marker (AcDbTableStyle)

280          Version number:
             0 = 2010

3            Table style description (string; 255 characters maximum)

70           FlowDirection (integer):
             0 = Down
             1 = Up

71           Flags (bit-coded)

40           Horizontal cell margin (real; default = 0.06)

41           Vertical cell margin (real; default = 0.06)

280          Flag for whether the title is suppressed:
             0 = Not suppressed
             1 = Suppressed

281          Flag for whether the column heading is suppressed:
             0 = Not suppressed
             1 = Suppressed

             The following group codes are repeated for every cell in the table

7            Text style name (string; default = STANDARD)

140          Text height (real)

170          Cell alignment (integer)

62           Text color (integer; default = BYBLOCK)

63           Cell fill color (integer; default = 7)

283          Flag for whether background color is enabled (default = 0):
<!-- PDF page 215 (printed 207) -->

TABLESTYLE group codes
Group code       Description
                 0 = Disabled
                 1 = Enabled

90               Cell data type

91               Cell unit type

274-279          Lineweight associated with each border type of the cell (default = kLnWtByBlock)

284-289          Flag for visibility associated with each border type of the cell (default = 1):
                 0 = Invisible
                 1 = Visible

64-69            Color value associated with each border type of the cell (default = BYBLOCK)
