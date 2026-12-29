<!-- Generated contents. Numbers are lines in this file. -->
  - 180: Understanding HP-GL/2 Syntax
  - 222: Notations Used to Express Syntax
  - 278: Omitting Optional Parameters
  - 307: Parameter Formats
<!-- Source starts below. -->

# HP-GL/2 Commands and Syntax

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 17 "An Introduction to HP-GL/2 Vector Graphics"; PDF pages 5-14.

<!-- PDF page 5 -->

There are two classes of commands used to print vector graphics:
PCL printer language commands and HP-GL/2 commands. As the
name implies, the PCL printer language commands are used when
in the PCL printer language mode. They define the area on the page
where HP-GL/2 graphics are printed and provide a means to enter
HP-GL/2 mode. The HP-GL/2 commands are used within HP-GL/2
mode. They define the image that is printed, and allow you to return
to the PCL printer language mode. The HP-GL/2 language has its
own syntax, and each command is listed in this section of the manual.

The vector graphics commands have been grouped into functional
categories. The categories are designated as shown in Table 17-1
through . Each of the command categories is discussed in its own
chapter, beginning with Chapter 19, The Configuration and Status
Group.

Table 17-1     The HP-GL/2 Commands by Group (1 of 5)

CONFIGURATION GROUP

CO              Comment

DF              Default Values

IN              Initialize

IP              Input P1 and P2

IR              Input Relative P1 and P2

IW              Input Window

PG1             Advance Page

RO              Rotate Coordinate System
RP1             Replot

SC              Scale
1. Ignored by HP LaserJet printers.
<!-- PDF page 6 -->

Table 17-2   The HP-GL/2 Commands by Group (2 of 5)

 VECTOR GROUP

 AA          Arc Absolute
 AR          Arc Relative

 AT          Absolute Arc Three Point

 BR          Bezier Relative

 BZ          Bezier Absolute
 CI          Circle

 PA          Plot Absolute

 PD          Pen Down
 PE          Polyline Encoded

 PR          Plot Relative

 PU          Pen Up

 RT          Relative Arc Three Point

Table 17-3   The HP-GL/2 Commands by Group (3 of 5)

 POLYGON GROUP

 EA           Edge Rectangle Absolute

 EP           Edge Polygon
 ER           Edge Rectangle Relative

 EW           Edge Wedge

 FP           Fill Polygon

 PM           Polygon Mode

 RA           Fill Rectangle Absolute

 RR           Fill Rectangle Relative

 WG           Fill Wedge
<!-- PDF page 7 -->

     Table 17-4    The HP-GL/2 Commands by Group (4 of 5)

     CHARACTER GROUP

     AD             Alternate Font Definition
     CF             Character Fill Mode

     CP             Character Plot

     DI             Absolute Direction

     DR             Relative Direction

     DT             Define Label Terminator

     DV             Define Variable Text Path

     ES             Extra Space

     FI1            Select Primary Font

     FN1            Select Secondary Font

     LB             Label
     LO             Label Origin

     SA             Select Alternate Font

     SB             Scalable or Bitmap Fonts

     SD             Standard Font Definition

     SI             Absolute Character Size

     SL             Character Slant

     SR             Relative Character Size

     SS             Select Standard font

     TD             Transparent Data
     1. These commands are part of HP-GL/2’s Dual Context Extensions.
<!-- PDF page 8 -->

Table 17-5     The HP-GL/2 Commands by Group (5 of 5)

 LINE AND FILL ATTRIBUTES GROUP

 AC            Anchor Corner
 FT            Fill Type

 LA             Line Attributes

 LT             Line Type

 PW             Pen Width

 RF             Raster Fill Definition

 SM             Symbol Mode

 SP             Select Pen

 SV1            Screened Vectors

 TR1            Transparency Mode

 UL             User-defined Line Type
 WU             Pen Width Unit Selection
1. These commands are part of the Palette Extensions to HP-GL/2.

As shown in the tables above, each HP-GL/2 command is a two-letter
mnemonic code designed to remind you of its function. For example,
IN is the Initialize command, SP is the Select Pen command, and CI
is the Circle command. Parameters are used with certain HP-GL/2
commands to tell the printer to complete the command in a particular
way.

### Understanding HP-GL/2 Syntax

HP-GL/2 commands have four components: a mnemonic,
parameter(s), separator(s), and a terminator. Refer to the following
illustration of a typical HP-GL/2 command and the description of its
components.
<!-- PDF page 9 -->

Figure 17-1 Typical HP-GL/2 Command

-  Mnemonic--The two-letter mnemonic reminds you of the
command’s function. The mnemonic can be uppercase or
lowercase.
-  Parameter(s)--Some commands have no parameters; for those
commands which have them, parameters can be either required
or optional (as indicated in the description of that command).
-  Separator(s)--When you use parameters, you must separate
them with a comma or space, or in the case of a numeric
parameter, with a + or - sign. (Commas are recommended
because some computers eliminate spaces, especially when
sending variables.)
-  Terminator--All commands require a terminator. Most HP-GL/2
commands are terminated by a semicolon or the first letter of the
next mnemonic, a white space, or a tab (exceptions: LB uses a
user-defined terminator; PE cannot use the first letter of the next
mnemonic). The last command prior to exiting HP-GL/2 mode
must be terminated with a semicolon.
The following illustration shows the flexibility of the syntax. Each
variation of the two-command sequence is permissible; however, the
method shown on the left is recommended in most instances. The
recommended method uses the first letter of the next mnemonic to
terminate commands, uses no space between the mnemonic and its
parameters, and separates parameters with a comma. (For clarity,
examples in this HP-GL/2 section of the manual use semicolons as
terminators, as shown in the middle example below.)

Figure 17-2 Illustration of Syntax Flexibility
<!-- PDF page 10 -->

The next section explains how the syntax of individual commands is
presented.

### Notations Used to Express Syntax

The following describes the notations used in the syntax section of
each command description:

Mnemonic
For readability, the mnemonic is shown in uppercase and separated
from the parameters and/or terminator.

parameters
Parameters are shown in italic.

[]
Parameters in square brackets are optional.

[param1,param2...[,param1,param2]]
These optional parameters must be paired.

params...params
These parameters may be given the number of times specified in the
command description.

text...text
This parameter indicates that you can type in a range of ASCII
characters, such as in the Label (LB) command.

(....)
Indicates that you can use a range of the previous parameter;
however, all X coordinates must have a corresponding Y coordinate.
<!-- PDF page 11 -->

Note    Remember that while X,Y coordinates are shown in parentheses in
text [for example (3,4) or (0,0)], the parentheses are not part of the
syntax. Do not enter these parentheses in your commands.

;
iCommand terminator. In most HP-GL/2 commands, a semicolon is
optional, and is shown in parentheses in most command syntax.

Notes   Three exceptions to the optional use of the semicolon as a command
terminator occur in the following commands: Polyline Encoded (PE),
Label (LB), and Comment (CO).

PE must be terminated by a semicolon. LB is terminated by the non-
printing end-of-text character (ETX - decimal 3), or a user-defined
character. The comment string of the CO command must be delimited
by double quotes.

A semicolon terminator is always required following the last
command prior to leaving HP-GL/2 mode.

,
A comma is always shown as the separator between parameters. A
space, +, or - is also valid (although not preferred). (A + or - is a valid
separator only for numeric parameters.)

### Omitting Optional Parameters

Some commands have optional parameters that take on default
values if they are omitted. When you omit a parameter, you must omit
all subsequent parameters in the same command (the Define Label
Terminator (DT) command is an exception).

For example, the Line Type (LT) command has three optional
parameters: type, pattern length, and mode. The following command
shows all three being used (type = 6, pattern length = 25, mode = 1).

        LT6,25,1
<!-- PDF page 12 -->

If you omit the second parameter you must also omit the third
parameter, as shown below:

        LT6

The printer uses the most recently specified pattern length and mode.
If you have not specified a length or mode since sending a Default
Values (DF) or Initialize (IN) command, the printer uses the
parameter’s defaults.

For example, if you send the following command (omitting the second
parameter), the printer interprets the “1” as the second parameter:

        LT6,1

### Parameter Formats

You must give parameters in the format (type of units) required by
each HP-GL/2 command. The required format is stated in the
parameter table of each command’s description, and is described as
follows.

1   Integer—An integer from –1,073,741,823 (–2^30 +1) to
    1,073,741,823 (2^30 – 1). The printer automatically rounds
    fractional parameters to the nearest integer within the range.
    Sending a number outside the parameter range may produce
    unexpected results.

2   Clamped Integer—An integer from –32,768 (–2^15) to 32,767
    (2^15 –1). The printer automatically rounds fractional parameters
    to the nearest integer. Sending a number outside this range does
    not cause an error, but the number is “clamped” to the limits of the
    range. For example, when parsing a clamped integer, the printer
    treats all numbers above 32,767 as 32,767.

 Certain commands have parameters which are restricted to a smaller
range. These ranges are listed in the parameter tables for each
command. Sending a number outside the reduced parameter range
may produce unexpected results.

3   Real—A number with an integer portion from –1,073,741,823
    (–2^30 +1) to 1,073,741,823 (2^30 – 1). You are assured of at least
    6 significant digits (including integer and fractional portion). You
    may omit the decimal point when no decimal fraction is specified.
    Sending a number outside the parameter range may produce
    unexpected results.
<!-- PDF page 13 -->

4   Clamped Real—A number with an integer portion from –32,768
    to 32,767; you are assured of at least 6 significant digits
    (including integer and fractional portion). You may omit the
    decimal point when no decimal fraction is specified. Sending a
    number outside this range does not cause an error, but the
    number is “clamped” to the limits of the range. For example, the
    printer treats all numbers above 32,767 as 32,767.

    Certain commands have parameters which are restricted to a
    smaller range. These ranges are listed in the parameter tables
    for each command. Sending a number outside the reduced
    parameter range may produce unexpected results.

5   Label—Any sequence of characters. In the HP-GL/2 language,
    text is described using the term “label.” Refer to the Label (LB)
    command in Chapter 23 for a complete description.

Note    Numbers within the above-mentioned ranges do not cause errors;
however, the range may exceed the printer’s physical printing area.
Numbers that move the pen position outside the effective window
result in image clipping. This topic is discussed in more detail later
in this chapter under “The Vector Graphics Limits.”

When you see the term “current units” in a parameter table, the unit
system of that parameter depends on whether scaling is on or off.
When scaling is on, the units are user-units; when scaling is off, the
units are plotter units (described under “Units of Measure” later in
this chapter).

Notes   The printer cannot use exponential format numbers (for example,
6.03E8). If you are using a computer or language that uses the
exponential format, you must use integer variables or a formatting
technique to output fixed-point real numbers.

Parameter values less than the range maximum are passed by the
parser; these values may subsequently be unscaled into resolution
units (e.g. 7200 units-per-inch) that exceed the device-dependent
internally representable number range. If this occurs, the device
enters a LOST mode; all relative drawing commands are ignored until
a command is received which specifies an absolute move to a point
within the internally representable number range.
<!-- PDF page 14 -->

Notes          When LOST mode is entered, the pen is raised and the following
commands are ignored: AA, AR, AT, CI, CP, EA, ER, EW, LB, PE, PM,
PR, RA, RR, RT, and WG.

The commands allowed in LOST mode are: AC, AD, CF, CO, DF, DI,
DR, DT, DV, ES, FT, IN, IP, IR, IW, LA, LO, LT, PA, PD, PG, PU, PW,
RF, RO, RP, SA, SB, SC, SD, SI, SL, SM, SP, SR, SS, TD, UL, WU,
and the PM1/PM2 forms of PM.

The commands IN, PG, RP, and PA, with in-range parameters, clear
LOST mode, PD and PU in absolute plotting mode, with in-range
parameters, also clear LOST mode. When PD clears LOST mode, a
line is drawn from the last valid current position to the first point in the
PD parameter sequence. If PA clears LOST mode, the pen will not go
down until a PD command is received.
