# SECTION

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 206-210 (printed pages 198-202).

<!-- PDF page 206 (printed 198) -->

             Section manager and section settings group codes.
<!-- PDF page 207 (printed 199) -->

### Section Manager

             The following group codes apply to SECTIONMANAGER objects. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

SECTIONMANAGER group codes
Group code    Description

0             Object name (SECTIONMANAGER)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary

102           End of persistent reactors group, always “}”

330           Soft-owner ID/handle to owner object

100           Subclass marker (AcDbSectionManager)

70            Requires full update flag

90            Number of sections

330           Soft-pointer ID/handle to section entities (repeats for number of sections)

### Section Settings

             The following group codes apply to SECTIONSETTINGS objects. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

SECTIONSETTINGS group codes
Group code    Description

0             Object name (SECTIONSETTINGS)

5             Handle
<!-- PDF page 208 (printed 200) -->

SECTIONSETTINGS group codes
Group code    Description

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary

102           End of persistent reactors group, always “}”

330           Soft-owner ID/handle to owner object

100           Subclass marker (AcDbSectionSettings)

90            Section type

91            Number of generation settings

              Section Type Settings data follows

### Section Type Settings

             The following group codes apply to Section Type settings. For information
             about abbreviations and formatting used in this table, see Formatting
             Conventions in This Reference on page 2.

Section Type Settings group codes
Group code    Description

1             “SectionTypeSettings” marker

90            Section type

91            Generation option flag

92            Number of source objects

330           Soft-pointer ID/handle to source objects (repeats for number of source objects)

331           Soft-pointer ID/handle to destination block object

1             Destination file name
<!-- PDF page 209 (printed 201) -->

Section Type Settings group codes
Group code     Description

93             Number of generation settings

2              “SectionGeometrySettings” data marker

               Section geometry settings data

3              “SectionTypeSettingsEnd” marker

### Section Geometry Settings

             The following group codes apply to Section geometry settings. For information
             about abbreviations and formatting used in this table, see Formatting
             Conventions in This Reference on page 2.

Section geometry settings group codes
Group code     Description

90             Section type

91             Geometry count

92             Bitflags

63             Color data

8              Layer name

6              Linetype name

40             Linetype scale

1              Plotstyle name

370            Line weight

70             Face transparency

71             Edge transparency
<!-- PDF page 210 (printed 202) -->

Section geometry settings group codes
Group code       Description

72               Hatch pattern type

2                Hatch pattern name

41               Hatch angle

42               Hatch scale

43               Hatch spacing

3                “SectionGeometrySettingsEnd” data marker
