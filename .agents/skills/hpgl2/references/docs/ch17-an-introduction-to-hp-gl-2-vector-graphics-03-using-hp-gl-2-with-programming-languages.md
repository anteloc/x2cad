# Using HP-GL/2 With Programming Languages

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 17 "An Introduction to HP-GL/2 Vector Graphics"; PDF pages 15-16.

<!-- PDF page 15 -->

The HP-GL/2 examples included in this manual are given in a
“generic” format (they show the commands required to perform a
specific function but usually do not use a specific programming
language). In most cases, the commands are accompanied by a brief
description of the command being used.

To see how HP-GL/2 commands are used in BASIC and the C
programming language, see the following examples.

### Example: BASIC

This example uses BASIC to print three lines forming a simple
triangle (shown below).

10 LPRINT CHR$(27);“E”; :REM Reset the printer
20 LPRINT CHR$(27);“%0B”; :REM Enter HP-GL/2 Mode
30 LPRINT “IN”; :REM Initialize HP-GL/2 Mode
40 LPRINT “SP1PA10,10”; :REM Select Pen & move to 10,10
50 LPRINT “PD2500,10,10,1500,10,10;”; :REM Pen down & draw
60 LPRINT CHR$(27);“%0A”; :REM Enter PCL Mode
70 LPRINT CHR$(27);“E”; :REM Reset to end job/eject page

Figure 17-3
<!-- PDF page 16 -->

### Example: C Programming Language

This example uses the C programming language to print the same
three lines shown on the previous page.

Table 17-6
#include <stdio.h>
main()
{
FILE *prn;
prn = fopen(“PRN”,“wb”);                 /* open the printer */
fprintf(prn,“033E”);                     /* EC E to reset printer */
fprintf(prn,“033%%>0B”);                 /* Enter HP-GL/2 */
fprintf(prn,“IN”);                       /* Initialize HP-GL/2 Mode */
fprintf(prn,“SP1PA10,10”);               /* Select pen 1 & move to 10,10 */
fprintf(prn,“PD2500,10,10,1500,10,10;”); /* Pen down & draw */
fprintf(prn,“033%%0A”);                  /* enter PCL at previous CAP */
fprintf(prn,“033E”);                     /* Reset to end job/eject page */
}

> Erratum added by this conversion: the typeset C listing above lost its backslashes and has a stray `>`
> (the PDF has the same errors). The escape strings are `"\033E"`, `"\033%%0B"` and `"\033%%0A"`.
