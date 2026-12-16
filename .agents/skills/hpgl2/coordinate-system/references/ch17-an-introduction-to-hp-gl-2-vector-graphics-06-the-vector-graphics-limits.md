# The Vector Graphics Limits

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 17 "An Introduction to HP-GL/2 Vector Graphics"; PDF pages 21-21.

<!-- PDF page 21 -->

The area on the page where a vector graphics image can be printed
is determined by the intersection of the following four boundaries:

-  Hard-clip Limits
-  Soft-clip Window
-  PCL Logical Page
-  PCL Picture Frame
The hard-clip limit refers to the boundaries resulting from the physical
limits of the printer (in PCL mode, this is referred to as the printable
area). The soft-clip limit refers to the area defined using the HP-GL/2
Input Window (IW) command. The intersection of all these areas is
the effective window. An HP-GL/2 graphic appears on the page only
if it falls within the effective window.

Figure 17-8 The Effective Window

Note     For more information on the PCL coordinate system and the PCL 5
printer’s printable limits, see Chapter 2.
