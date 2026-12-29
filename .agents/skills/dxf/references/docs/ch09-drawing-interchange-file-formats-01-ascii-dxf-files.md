<!-- Generated contents. Numbers are lines in this file. -->
  - 24: General DXF File Structure
  - 80: Group Codes in DXF Files
  - 105: Header Group Codes in DXF Files
  - 126: Class Group Codes in DXF Files
  - 153: Symbol Table Group Codes in DXF Files
  - 327: Blocks Group Codes in DXF Files
  - 381: Entity Group Codes in DXF Files
  - 409: Object Group Codes in DXF Files
  - 441: Writing a DXF Interface Program
<!-- Source starts below. -->

# ASCII DXF Files

> AutoCAD 2012 DXF Reference, Chapter 9 "Drawing Interchange File Formats"; PDF pages 225-242 (printed pages 217-234).

<!-- PDF page 225 (printed 217) -->

              This section describes the format of ASCII DXF files. It contains information
              that is needed only if you write your own programs to process DXF files or work
                                                             ®                 ®
              with entity information obtained by AutoLISP and ObjectARX applications.

### General DXF File Structure

              Essentially, a DXF file is composed of pairs of codes and associated values. The
              codes, known as group codes, indicate the type of value that follows. Using these
              group code and value pairs, a DXF file is organized into sections composed of
              records, which are composed of a group code and a data item. Each group code
              and value are on their own line in the DXF file.
              Each section starts with a group code 0 followed by the string SECTION. This
              is followed by a group code 2 and a string indicating the name of the section
              (for example, HEADER). Each section is composed of group codes and values
              that define its elements. A section ends with a 0 followed by the string ENDSEC.

                                                                                           217
<!-- PDF page 226 (printed 218) -->

            It may be helpful to produce a DXF file from a small drawing, print it, and
            refer to it while reading the information presented in this section.
            The overall organization of a DXF file is as follows:

            -   HEADER section. Contains general information about the drawing. It consists
                of an AutoCAD database version number and a number of system variables.
                Each parameter contains a variable name and its associated value.

            -   CLASSES section. Holds the information for application-defined classes,
                whose instances appear in the BLOCKS, ENTITIES, and OBJECTS sections
                of the database. A class definition is permanently fixed in class hierarchy.

            -   TABLES section.Contains definitions for the following symbol tables:
                APPID (application identification table)
                BLOCK_RECORD (block reference table)
                DIMSTYLE (dimension style table)
                LAYER (layer table)
                LTYPE (linetype table)
                STYLE (text style table)
                UCS (user coordinate system table)
                VIEW (view table)
                VPORT (viewport configuration table)

            -   BLOCKS section. Contains block definition and drawing entities that make
                up each block reference in the drawing.

            -   ENTITIES section. Contains the graphical objects (entities) in the drawing,
                including block references (insert entities).

            -   OBJECTS section. Contains the nongraphical objects in the drawing. All
                objects that are not entities or symbol table records or symbol tables are
                stored in this section. Examples of entries in the OBJECTS section are
                dictionaries that contain mline styles and groups.

            -   THUMBNAILIMAGE section. Contains the preview image data for the drawing.
                This section is optional.

            If you use the Select Objects option of the SAVE or SAVEAS command, the
            ENTITIES section of the resulting DXF file contains only the entities you select.
<!-- PDF page 227 (printed 219) -->

### Group Codes in DXF Files

         Group codes and the associated values define a specific aspect of an object or
         entity. The line immediately following the group code is the associated value.
         This value can be a string, an integer, or a floating-point value, such as the X
         coordinate of a point. The lines following the second line of the group, if any,
         are determined by the group definition and the data associated with the group.
         Special group codes are used as file separators, such as markers for the
         beginning and end of sections, tables, and the end of the file itself.
         Entities, objects, classes, tables and table entries, and file separators are
         introduced with a 0 group code that is followed by a name describing the
         group.
         The maximum DXF file string length is 256 characters. If your AutoCAD
         drawing contains strings that exceed this number, those strings are truncated
         during SAVE, SAVEAS, and WBLOCK. OPEN and INSERT fail if your DXF file
         contains strings that exceed this number.

#### ASCII Control Characters in DXF Files

         SAVEAS handles ASCII control characters in text strings by expanding the
         character into a caret (^) followed by the appropriate letter. For example, an
         ASCII Control-G (BEL, decimal code 7) is written as ^G. If the text itself
         contains a caret character, it is expanded to caret, space (^). OPEN and INSERT
         perform the complementary conversion.

### Header Group Codes in DXF Files

         Applications can retrieve the values of these variables with the AutoLISP getvar
         function.
         The following is an example of the HEADER section of a DXF™ file:

         0                        Beginning of HEADER section
         SECTION
         2
         HEADER

         9                        Repeats for each header variable
         $<variable>
         <group code>
<!-- PDF page 228 (printed 220) -->

           <value>

           0                       End of HEADER section
           ENDSEC

### Class Group Codes in DXF Files

           The following is an example of the CLASSES section of a DXF file:

           0                       Beginning of CLASSES section
           SECTION
           2
           CLASSES

           0                       Repeats for each entry
           CLASS
           1
           <class dxf record>
           2
           <class name>
           3
           <app name>
           90
           <flag>
           280
           <flag>
           281
           <flag>

           0                       End of CLASSES section
           ENDSEC

### Symbol Table Group Codes in DXF Files

           The following is an example of the TABLES section of a DXF file.

           0                       Beginning of TABLES section
           SECTION
           2
           TABLES
<!-- PDF page 229 (printed 221) -->

        0                       Common table group codes; repeats for
        TABLE                   each entry
        2
        <table type>
        5
        <handle>
        100
        AcDbSymbolTable
        70
        <max. entries>

        0                       Table entry data; repeats for each table
        <table type>            record
        5
        <handle>
        100
        AcDbSymbolTableRe-
        cord
        .
        . <data>
        .

        0                       End of table
        ENDTAB

        0                       End of TABLES section
        ENDSEC

#### Symbol Table Example

        This DXF sequence represents three full objects: the symbol table itself plus
        two entries.

        0

        TABLE                   Indicates a symbol table entry

        2

        STYLE                   Text style symbol table entry. Exception to
                                rule that code 0 fully defines type
<!-- PDF page 230 (printed 222) -->

           5

           1C                    STYLE table handle; same as for entities
                                 and other objects

           70

           3                     Maximum number of STYLE table records
                                 to follow (pre-Release 13 field)

           1001

           APP_X                 APP_X has put xdata on a symbol table

           1040

           42.0                  Just a single floating-point number

           0

           STYLE                 Beginning of first element in the STYLE
                                 symbol table

           5

           3A                    The first entry's handle (DIMSTYLE entries
                                 will have 105 here)

           2

           ENTRY_1               The first entry's text name

           70

           64                    Standard flag values

           40

           .4                    Text height

           41

           1.0                   Width scale factor
<!-- PDF page 231 (printed 223) -->

50

0.0              Oblique angle

71

0                Text generation flags

42

0.4              Last height used

3

BUFONTS.TXT      Primary font file name

0

STYLE            Second entry begins. No xdata or persistent
                 reactors on first entry

5

C2               Second entry handle

2

ENTRY_2          Second entry text name

...

...              Other fields down to group code 3

3

BUFONTS.TXT      Primary font file name and last object
                 type—specific group

102

{ACAD_REACTORS   This entry has two persistent reactors

330
<!-- PDF page 232 (printed 224) -->

           3C2                    Soft ID to first reactor object

           330

           41B                    Soft ID to first reactor object

           102

           }                      Indicates the end of the reactor set

           1001

           APP_1                  Xdata attached to this entry

           1070

           45

           1001

           APP_2

           1004

           18A5B3EF2C199A

           0

           UCS                    Start of UCS table (and end of previous re-
                                  cord and table)

### Blocks Group Codes in DXF Files

           The following is an example of the BLOCKS section of a DXF file:

           0                      Beginning of BLOCKS section
           SECTION
           2
           BLOCKS

           0                      Begins each block entry (a block entity
                                  definition)
<!-- PDF page 233 (printed 225) -->

BLOCK
5
<handle>
100
AcDbEntity
8
<layer>
100
AcDbBlockBegin
2
<block name>
70
<flag>
10
<X value>
20
<Y value>
30
<Z value>
3
<block name>
1
<xref path>

0                One entry for each entity definition within
<entity type>    the block
.
. <data>
.

0                End of each block entry (an endblk entity
ENDBLK           definition)
5
<handle>
100
AcDbBlockEnd

0                End of BLOCKS section
ENDSEC
<!-- PDF page 234 (printed 226) -->

### Entity Group Codes in DXF Files

           The following is an example of the ENTITIES section of a DXF file:

           0                       Beginning of ENTITIES section
           SECTION
           2
           ENTITIES

           0                       One entry for each entity definition
           <entity type>
           5
           <handle>
           330
           <pointer to owner>
           100
           AcDbEntity
           8
           <layer>
           100
           AcDb<classname>
           .
           . <data>
           .

           0                       End of ENTITIES section
           ENDSEC

### Object Group Codes in DXF Files

           The following is an example of the OBJECTS section of a DXF file:

           0                       Beginning of OBJECTS section
           SECTION
           2
           OBJECTS

           0                       Beginning of named object dictionary (root
           DICTIONARY              dictionary object)
           5
           <handle>
           100
<!-- PDF page 235 (printed 227) -->

       AcDbDictionary

       3                       Repeats for each entry
       <dictionary name>
       350
       <handle of child>

       0                       Groups of object data
       <object type>
       .
       . <data>
       .

       0                       End of OBJECTS section
       ENDSEC

### Writing a DXF Interface Program

       Writing a program that communicates with AutoCAD by means of the DXF
       file appears more difficult than it actually is. The DXF format makes it easy
       to ignore information you don't need, while reading the information you do
       need.
<!-- PDF page 236 (printed 228) -->

#### Reading a DXF File

           The following example is a simple Visual Basic 6 program that reads a DXF
           file and extracts specific codes and values from a given object in a given section.
<!-- PDF page 237 (printed 229) -->

' ReadDXF extracts specified code/value pairs from a DXF file.
' This function requires four string parameters, a valid DXF
' file name, a DXF section name, the name of an object in that
' section, and a comma delimited list of codes.
'
Function ReadDXF( _
        ByVal dxfFile As String, ByVal strSection As String, _
        ByVal strObject As String, ByVal strCodeList As String)
    Dim tmpCode, lastObj As String
    Open dxfFile For Input As #1
    ' Get the first code/value pair
    codes = ReadCodes
    ' Loop through the whole file until the "EOF" line
    While codes(1) <> "EOF"
        ' If the group code is '0' and the value is 'SECTION' ..
        If codes(0) = "0" And codes(1) = "SECTION" Then
 ' This must be a new section, so get the next
 ' code/value pair.
 codes = ReadCodes()
 ' If this section is the right one ..
 If codes(1) = strSection Then
 ' Get the next code/value pair and ..
 codes = ReadCodes
 ' Loop through this section until the 'ENDSEC'
 While codes(1) <> "ENDSEC"
 ' While in a section, all '0' codes indicate
 ' an object. If you find a '0' store the
 ' object name for future use.
 If codes(0) = "0" Then lastObj = codes(1)
 ' If this object is one you're interested in
 If lastObj = strObject Then
 ' Surround the code with commas
 tmpCode = "," & codes(0) & ","
 ' If this code is in the list of codes ..
 If InStr(strCodeList, tmpCode) Then
 ' Append the return value.
 ReadDXF = ReadDXF & _
 codes(0) & "=" & codes(1) & vbCrLf
 End If
 End If
 ' Read another code/value pair
 codes = ReadCodes
 Wend
<!-- PDF page 238 (printed 230) -->

                End If
                       Else
                codes = ReadCodes
                       End If
                   Wend
                   Close #1
               End Function
               ' ReadCodes reads two lines from an open file and returns a two
               item
               ' array, a group code and its value. As long as a DXF file is read

               ' two lines at a time, all should be fine. However, to make your
               ' code more reliable, you should add some additional error and
               ' other checking.
               '
               Function ReadCodes() As Variant
                   Dim codeStr, valStr As String
                   Line Input #1, codeStr
                   Line Input #1, valStr
                   ' Trim the leading and trailing space from the code
                   ReadCodes = Array(Trim(codeStr), valStr)
               End Function

#### Writing a DXF File

           Writing a program that creates a DXF file can be more difficult than one that
           reads a DXF file, because you must maintain consistency within the drawing
           in order for AutoCAD to find the file acceptable. AutoCAD lets you omit many
           items in a DXF file and still obtain a usable drawing.

           -   The entire HEADER section can be omitted if you don't set header variables.

           -   Any of the tables in the TABLES section can be omitted if you don't need
               to make entries, and the entire TABLES section can be dropped if nothing
               in it is required.

           -   If you define any linetypes in the LTYPE table, this table must appear before
               the LAYER table.

           -   If no block definitions are used in the drawing, the BLOCKS section can
               be omitted.

           -   If present, the BLOCKS section must appear before the ENTITIES section.
<!-- PDF page 239 (printed 231) -->

-   Within the ENTITIES section, you can reference layer names even though
    you haven't defined them in the LAYER table. Such layers are automatically
    created with color 7 and the CONTINUOUS linetype.

-   The EOF item must be present at the end of file.
<!-- PDF page 240 (printed 232) -->

           The following Visual Basic 6 subroutine constructs a DXF file representing a
           polygon.
<!-- PDF page 241 (printed 233) -->

' WriteDXFPolygon creates a minimal DXF file that only contains
' the ENTITIES section. This subroutine requires five parameters,
' the DXF file name, the number of sides for the polygon, the X
' and Y coordinates for the bottom end of the right-most side
' (it starts in a vertical direction), and the length for each
' side. Note that because this only requests 2D points, it does
' not include the Z coordinates (codes 30 and 31). The lines are
' placed on the layer "Polygon."
'
Sub WriteDXFPolygon( _
        dxfFile As String, iSides As Integer, _
        dblX As Double, dblY As Double, dblLen As Double)
    Dim i As Integer
    Dim dblA1, dblA, dblPI, dblNX, dblNY As Double
    Open dxfFile For Output As #1
    Print #1, 0
    Print #1, "SECTION"
    Print #1, 2
    Print #1, "ENTITIES"
    dblPI = Atn(1) * 4
    dblA1 = (2 * dblPI) / iSides
    dblA = dblPI / 2
    For i = 1 To iSides
        Print #1, 0
        Print #1, "LINE"
        Print #1, 8
        Print #1, "Polygon"
        Print #1, 10
        Print #1, dblX
        Print #1, 20
        Print #1, dblY
        dblNX = dblLen * Cos(dblA) + dblX
        dblNY = dblLen * Sin(dblA) + dblY
        Print #1, 11
        Print #1, dblNX
        Print #1, 21
        Print #1, dblNY
        dblX = dblNX
        dblY = dblNY
        dblA = dblA + dblA1
    Next i
    Print #1, 0
    Print #1, "ENDSEC"
<!-- PDF page 242 (printed 234) -->

                   Print #1, 0
                   Print #1, "EOF"
                   Close #1
               End Sub

           As long as a properly formatted item appears on the line on which the data
           is expected, DXFIN accepts it. (Of course, string items should not have leading
           spaces unless these are intended to be part of the string.) This BASIC program
           takes advantage of this flexibility in input format and does not generate a file
           exactly like one generated by AutoCAD.
           In the case of an error in using DXFIN to load, AutoCAD reports the error with
           a message indicating the nature of the error and the last line processed in the
           DXF file before the error was detected. This may not be the line on which the
           error occurred, especially in the case of errors such as the omission of required
           groups.
