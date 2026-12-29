<!-- Generated contents. Numbers are lines in this file. -->
  - 136: Encoding PE Flag Values and X,Y Coordinates
  - 320: Example: Using the PE Command
<!-- Source starts below. -->

# PE, Polyline Encoded

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 126-135.

<!-- PDF page 126 -->

This command incorporates the PA, PR, PU, PD, and SP commands
into an encrypted format that substantially decreases the size of your
file and the time required for data transmission. (This command is
especially useful when using an RS-232-C interface.)

         PE [flag[value]]|coord_pair...[flag[value]]|coord_pair;

or

         PE;

Note         Parameter values are self-terminating; do not use commas with this
command. Also, you must use a semicolon to terminate PE.

 Parameter           Format        Functional Range             Default

 flag                character     ‘:’, ‘<’, ‘>’, ‘=’, or ‘7’   no default

 value               character     flag dependent*

 coordinate pair     character     -2^30 to 2^30 -1               no default

 * Refer to the table following the parameter description.

Lines are drawn using the current line type and current units. The
printer draws to all points with the pen down unless a pen up flag
precedes the X,Y coordinates. If the final move is made with the pen
up, the pen remains in the up position; otherwise the pen is left in the
down position.

The PE command causes the printer to interpret coordinate pairs as
relative coordinates unless they are preceded by an absolute value
flag (=). Relative integer coordinates produce the most compact data
stream. For best results, scale your drawings so you use only integer
coordinates and use relative plotting mode. After PE is executed, the
previous plotting mode (absolute or relative) is restored.
<!-- PDF page 127 -->

The PE command represents vectors in base 64 (default) or base 32
(explained under Encoding PE Flag Values and X,Y Coordinates).
In parameter value data, all spaces, delete characters, control
characters, as well as ASCII characters 128-160 and 255 are ignored.

-  No parameters — Updates the Carriage Return point. The PE
command without parameters does not affect the pen’s current
location or up/down status.
-  Flag — Indicates how the printer interprets subsequent values.
Flags are ASCII characters and are not encoded. The printer
disregards the eighth bit of a flag (fro example, a character code
of 61 and a character code of 189 both send a ‘=’ [the absolute
flag]).

Table 20-22

Flag          Meaning      Description

:             Select Pen   Indicates that the subsequent value is
                       the desired pen number. A PE command
                       without pen select defaults to the
                       currently selected pen.

<             Pen Up       Raises the pen and moves to the
                       subsequent coordinate pair value. (All
                       coordinate pair values not preceded by
                       a pen up flag are considered pen down
                       moves.)*

>             Fractional   Indicates that the subsequent value
          Data         specifies the number of fractional binary
                       bits contained in the coordinate data.
                       Default is zero.

=             Absolute     Indicates that the next point is defined by
                       absolute coordinates.
7             7-bit Mode   Indicates that all subsequent coordinate
                       pair values should be interpreted in 7-bit
                       mode. Once you send a seven-bit flag,
                       base 32 is used and eighth bits are
                       ignored for the remainder of the
                       command.

* We recommend you always follow a pen up flag with a relative move
of (0,0). This ensures that the next plotting coordinates are drawn.
<!-- PDF page 128 -->

Note         Because SP is not allowed in polygon mode, if you select a pen within
PE while in polygon mode, the Select Pen command is ignored.

-   Value — Specifies data according to the preceding flag. For
     example, a value following a select-pen flag should be a pen
     number. Flag values are encoded in the same manner as
     coordinate data. Instructions for encoding flag values follow
     the parameter descriptions.
-   Pen Number — Specifies the pen to be selected (black [1] or
     white [0]). The pen number must be encoded into a base 64
     or base 32 equivalent.
-   Number of Fractional Binary Bits — Specifies the number of
     fractional binary bits contained in the coordinate data. The
     number of fractional binary bits must be encoded into a base 64
     or base 32 equivalent (see the explanation on the next page).

Table 20-23

 Value                                            Format           Range1

 pen number                                       integer          0 to 1

 number of fractional binary bits                 integer          -26 to 26
 1. PR and PE have extended ranges of -2^30 to 2^30 - 1 plotter units. If the current pen
    position goes out of this range, the printer ignores plotting commands until it
    receives an absolute PA or PE coordinate within the extended ranges.

-   X,Y Coordinates — Specifies a coordinate pair encoded into a
     base 64 (default) or a base 32 equivalent. Use base 64 if your
     system can send 8 bits of data without parity. Use 7-bit mode and
     base 32 coordinate values if your system requires a parity bit.
-   When you are in symbol mode (refer to the SM command in
     Chapter 22, The Line and Fill Attributes Group), PE draws the
     specified symbol at each X,Y coordinate. When you are in
     polygon mode (refer to the PM command in Chapter 21, The
     Polygon Group), the X,Y coordinates enter the polygon buffer;
     they are used when the polygon is edged or filled.
<!-- PDF page 129 -->

### Encoding PE Flag Values and X,Y Coordinates

Flag values and X,Y coordinates are encoded into a base 64 (default)
or base 32 equivalent (7-bit mode).

The following steps give a generic algorithm for encoding a number.
Assume x is the number to be encoded. Use steps 1 and 2 only if
you are encoding fractional data; otherwise, begin with step 3.

Note   When converting numbers to base 32 or 64 (step 4 in the following
instructions), note that highest order digits are always in the high
range, all other digits are in the low range. Therefore, if there is
only one digit in a number, it is in the high range.

Table 20-24 Procedure to encode a number

STEPS                                        EXAMPLE

1. Fraction adjustment. If you are           x = 82.83
using fractional data, this step converts
the number of decimal places in your
data to the number of binary fractional
bits. Assume "n" is the number of
fractional binary bits specified by the
fractional data flag.

a. Multiply the number of decimal            2 × 3.33 = 6.66
places contained in the data by 3.33.

b. Round that number up to the next
integer to get integer n.

n = round (decimal places &times;           n=7
3.33)

x = x &times; 2n                            x = 82.83 × 27 =
                                            10,525.42
<!-- PDF page 130 -->

Table 20-24 Procedure to encode a number (continued)

 2. Round to an integer. Round the
 results of step 1 to the nearest integer.

 x = round (x)                                x = round (10,525.42) =
                                              10,525

 3. Set the sign bit. If x is positive,
 multiply it by two. If x is negative,
 multiply the absolute value of x by two
 and add one. This sets the sign bit.

 if (x &geq; 0)

 x=2×x                                        x = 2 × 10,525 = 21,050

 else

 x = 2 × abs(x) + 1

 4. Convert the number to base 64 or 32 and encode the data.
 Convert x to a base 64 number if your system sends 8 bits without
 parity. Convert x to a base 32 number if your system sends 7 bits
 with parity (seven-bit flag is sent).

 Encode each base 64 or 32 digit into the ASCII character range, as
 described below. Output each character as it is encoded, starting
 with the least significant digit. The most significant digit is used to
 terminate the number and is encoded into a different ASCII
 character range than the low order digits.

 Each number in a coordinate pair is represented as zero or more
 non-terminator characters, followed by a terminator character. A
 character is a non-terminator or terminator depending on the range
 it is in; refer to the following table. For example, in base 64 there
 are 64 non-terminator and 64 terminator characters. Either kind
 represents a "digit."
<!-- PDF page 131 -->

Table 20-25 Terminator and non-terminator characters

Range Type                         Non-terminator        Terminator

8-bit Range (base 64)               63-126               191-254
7-bit Range (base 32)               63-94                95-126

Note   Values following the fractional data or select pen flag also must be
encoded.

while n &geq; base
output CHR$(63 + (n MOD base))
n = n DIV base
end
if base = 64 then n = 191 + n
if base = 32 then n = 95 + n
output CHR$(n)

Table 20-26 Procedure for determining base range

STEPS                                   EXAMPLE

Base 64. Encode all the low order       21,050 &div; 4096 = 5
digits into the ASCII range 63 to       remainder 570
126. For a digit with value i, use
                                570 &div; 64 = 8 remainder
ASCII character "+CHR$(F) ’’
                                58
CHR$(63 + i).| Encode the highest
order digit (or the single digit in a   5 - 4096ths place
one-digit number) into the range
                                58 - 1's place
191 to 254.

                                Low order digit: 1's place
                                (63-126)
                                63 + 58 = 121
                                CHR$ (121)
<!-- PDF page 132 -->

Table 20-26 Procedure for determining base range (continued)

                                      Next order digit: 64ths place
                                      (63-126)
                                      63 + 8 = 71
                                      CHR$ (71)

                                      High order digit: 4096ths
                                      place (191-254)
                                      191 + 5 = 196
                                      CHR$ (196)

 Base 32. Encode all the low order    21,050 &div; 1024 = 20
 digits into the ASCII range 63 to    remainder 570
 94. For a digit with value i, use
                                      570 &div; 32 = 17
 ASCII character CHR$(63 + i).|
                                      remainder 26
 Encode the highest order digit (or
 the single digit in a one-digit      20 - 1024ths place
 number) into the range 95 to 126.
                                      17 - 32nds place
                                      26 - 1's place

                                      Low order digit: 1's (range
                                      63-94)
                                      63 + 26 = 89
                                      CHR$(89)

                                      Next order digit: 32's place
                                      (63-94)
                                      63 + 17 = 80
                                      CHR$ (80)

                                      High order digit: 1024ths
                                      place (95-126)
                                      95 + 20 = 115
                                      CHR$ (115)
<!-- PDF page 133 -->

When using PE (in the default relative mode), the application program
does not know the current pen location after printing a label (normally,
the current pen location is updated to the end of the label.) If this
presents a problem in your program, follow these steps.

1   Create a flag called "lost" in your program.

2   After labeling (or any command which updates the current pen
location), set lost to true.

3   If lost = true at the beginning of the PE command, use an
absolute flag for the first coordinate pair only (subsequent
coordinates are interpreted as relative).

4   Set lost to false.

Note   At the beginning of your application program, set lost to true. Then,
specify the next coordinate in absolute mode (PA or PE=).

When converting and encoding data, note the following.

-  n DIV 64 = n.shift right.6 bits. You can optimize your application
by shifting 6 bits to the right since shifting is faster than division.
-  n MOD 64 = n.AND.63. The number is logically AND'd with 63.

### Example: Using the PE Command

The following BASIC program converts three relative real coordinates
to base 64.
``10 LPRINT CHR$(27);"E"; 'Reset the Printer.''
``20 LPRINT CHR$(27);"%0B"; 'Enter HP-GL/2 Mode.''
``30 LPRINT "IN;SC1,20,1,20,1;SP1;PU5,5;";''
``40 PRINT "Input number of fractional decimal places in data" ''
``50 INPUT F 'In this example, 2 decimal places (line 290).''
``60 'Calculate Number of Fractional Binary Bits ''
``70 F = F * 3.33 ''
``80 F = INT(F) ''
``90 A = F ''
``100 IF F >= 0 THEN F = 2*ABS(F) ELSE F = 2*ABS(F)+1 ''
``110 F = 191+F ''
``120 LPRINT #1, "PE>"+CHR$(F) ''
<!-- PDF page 134 -->

‘‘130 ’Convert coordinate data to base 64 ’’
‘‘140 FOR J = 1 to 6 ’’
‘‘150 READ C ’’
‘‘160 C = C * (2^A) ’’
‘‘170 C = INT(C) ’’
‘‘180 IF C = 0 THEN C = 2*C ELSE C = 2*ABS(C)+1 ’’
‘‘190 WHILE C = 64 ’’
‘‘200 LPRINT CHR$(63+(C MOD 64)) ’’
‘‘210 C = C64 ’’
‘‘220 WEND ’’
‘‘230 C = 191+C ’’
‘‘240 LPRINT CHR$(C) ’’
‘‘250 NEXT J ’’
‘‘260 LPRINT ";"; ’’
‘‘270 LPRINT CHR$(27);"%0A"; ’Enter PCL Mode ’’
‘‘280 LPRINT CHR$(27);"E"; ’Reset to eject page.’’
‘‘290 DATA 10.58,0,-5.58,10.67,-5,-10.67 ’’
‘‘300 END ’’

> Erratum added by this conversion: the typeset listing above lost three symbols (the PDF has the same gaps).
> Read line 180 as `IF C >= 0 THEN C = 2*C ELSE C = 2*ABS(C)+1`, line 190 as `WHILE C >= 64`
> and line 210 as `C = C \ 64` (integer division), as the encoding rules above describe.
> Table 20-24 also lost its superscripts: `x = x × 2n` means x × 2^n, and `82.83 × 27` means 82.83 × 2^7.

Figure 20-19
<!-- PDF page 135 -->

     Table 20-27

     Related Commands      Group

     PA, Plot Absolute     The Vector Group
     PD, Pen Down

     PR, Plot Relative

     PU, Pen Up

     LA, Line Attributes   Line and Fill Attributes Group

     LT, Line Type

     PW, Pen Width

     SM, Symbol Mode
