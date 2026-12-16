# The Scaling Points P1 and P2

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 19 "The Configuration and Status Group"; PDF pages 50-50.

<!-- PDF page 50 -->

When you scale a drawing, you define your own units of measure-
ment, which the printer then converts to plotter units. Scaling relies
on the relationship between two points: P1 and P2. These two points
are called the scaling points because they take on the user-unit
values that you specify with the Scale (SC) command. You can
change the locations of P1 and P2 using either the Input P1 and P2
(IP), or Input Relative P1 and P2 (IR) command.

P1 and P2 always represent an absolute location in relation to the
PCL Picture Frame, defined in plotter-units. They designate opposite
corners of a rectangular printing area within the picture frame. You
can change the size of the rectangular printing area and move it
anywhere within the picture frame, or even outside the picture frame,
depending on the plotter-unit coordinates you specify using the IP or
IR commands.
