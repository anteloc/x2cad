# Pen Status and Location

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 17 "An Introduction to HP-GL/2 Vector Graphics"; PDF pages 23-25.

<!-- PDF page 23 -->

Since printing vector graphics has traditionally been performed with
plotters, the terms pen and pen position are used to described the
HP-GL/2 cursor, the current active position (CAP) when in HP-GL/2
mode. Like a physical pen, this imaginary pen must be selected if you
want to draw images. Commands such as Pen Up (PU) or Pen Down
(PD), and phrases such as “current pen position” or “moving the pen”
apply to the imaginary pen just as they would a physical pen on a
plotter.

### Pen Status

Pen status refers to whether the “pen” is up or down. Use the Pen
Up (PU) command with X,Y coordinates to move the pen to the
desired printing location without drawing a line. Use the Pen Down
(PD) command with X,Y coordinates to lower the pen and begin
drawing from the current location to the first specified X,Y coordinate.

Upon entering HP-GL/2 mode for the first time following a reset (<Esc>E)
command, no pen has been selected and the pen is up. This means
that no lines are drawn when HP-GL commands are given until a pen
is selected. This can be done using the Select Pen (SP) command.

Most drawing commands require that the pen be lowered to produce
marks on the page. Once lowered with a Pen Down (PD) command,
the pen remains down for subsequent HP-GL/2 printing commands
until a Pen Up (PU) or Initialize (IN) command is issued. The pen
remains selected until a new SP command is received. You must be
aware of the pen’s up/down status to avoid drawing stray lines
between parts of your picture.

Note    Upon entry into HP-GL/2 mode, a good programming practice is to
select a pen and command a pen-up move to the initial starting
position. This ensures that a pen is selected and is in the proper
position to begin drawing.

Every time you use a PU or PD command, the printer updates the
pen up/down status. The following table shows the commands that
include an automatic PD command as part of their function. After
performing their complete function, they return the pen to its previous
up/down state.
<!-- PDF page 24 -->

Table 17-8      Commands That Include an Automatic Pen Down

 Command                             Group

CI     Circle                        The Vector Group

EA     Edge Rectangle Absolute       The Polygon Group

EP     Edge Polygon

ER     Edge Rectangle Relative

EW     Edge Wedge

FP     Fill Polygon

RA     Fill Rectangle Absolute

RR     Fill Rectangle Relative
WG     Fill Wedge

LB     Label                         The Character Group

SM     Symbol Mode                   The Line and Fill Attributes Group

Notes          Whenever the printer receives a Pen Down command, it produces
a dot at the current pen location. If the pen is already down when
the printer receives a command with an automatic Pen Down, the
unnecessary dot can mar your final output. For best results, include
a Pen Up (PU) command before any command with an automatic
Pen Down.

Only the portion of the pen falling within the effective window is
printed. The pen is centered on a line between the beginning and
end points, with half of the pen width falling on either side of this line.

The definition of each command tells you whether it has an automatic
pen down. If you find that part of your image is not drawn, make sure
your command sequence uses the PD command before the affected
commands.
<!-- PDF page 25 -->

     Pen Location
     Pen location refers to the X,Y coordinates of the current active
     position (CAP — the point at which the next HP-GL/2 command
     begins). Most commands, when completed, update the pen location.
     The next command then begins at that location. Some commands do
     not update the current pen location. The definition of each command
     tells you whether the current pen location is updated or restored. Use
     the Pen Up (PU) command with the desired X,Y coordinates to lift the
     pen and move it to a new location.

     The Default Values (DF) command does not reset the current pen
     location; the Initialize (IN) command moves it to the lower-left corner
     of the PCL Picture Frame. You should specify your beginning pen
     location for each HP-GL/2 drawing.
