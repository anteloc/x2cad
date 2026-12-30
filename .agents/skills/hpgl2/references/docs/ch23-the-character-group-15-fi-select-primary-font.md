# FI, Select Primary Font

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 298-300.

<!-- PDF page 298 -->

This command allows any accessible font that has been assigned a
font ID number to be selected as the primary (standard) font (the font
characteristics are assigned to the standard font). As mentioned, the
font must be accessible to the printer as either a resident font, a
downloaded font, or a loaded cartridge font. To be selected, the font
must have been previously assigned a font ID number in PCL mode.
Also, for scalable fonts, the FI command must be preceded by an SD
command specifying the font’s point size or pitch (see the “Using the
FI Command” example).

          FI font_ ID[;]

 Parameter          Format    Functional Range           Default

font_ID           integer    0 to 32767              no default

When the printer receives this command and the requested font is
present, the primary font characteristics are set to those of the
requested font. If the selected font is proportionally spaced, the
pitch characteristic is not changed.

Notes         This command does not select the font for label printing if you are
currently using the alternate font.

The FI and FN commands implicitly change the value of SB. For
example, if SB = 0 and FI selects a bitmap font, SB is set to 1. This
affects the performance of certain HP-GL/2 commands. Refer to SB
command later in this chapter.

### Example: Using the FI Command

The following example demonstrates assigning a font ID number from
within PCL mode, entering HP-GL/2 mode, using the FI command to
select that font, and printing a short line of text.
<!-- PDF page 299 -->

Table 23-28 Example: Using the FI Command
<Esc>E                  Reset the printer.
<Esc>*c15D              Specify a font ID number of 15.
<Esc>(s1p18v0s3b4148T   Select an 18-point Univers Bold font as the
            primary font.
<Esc>*c6F               Assign the currently selected font as a
            temporary font with the current ID number
            (15).
<Esc>%0B                Enter HP-GL/2 mode.

IN;                     Initialize HP-GL/2 mode.

SP1;                    Select pen number 1. Even though there is
            no physical pen, the SP command must
            be used to enable printing.

PA1500,1500;            Move to location (1500,1500).

DT#;                    Define “#” as a label terminator
            (non-printing).

LBLaserJet              Print “LaserJet Printers” in the currently
Printers CR-LF#;        selected font, which is the default Stick
            font; Carriage Return/Line Feed. (Note,
            label text should not contain carriage-
            returns or any control codes unless
            specifically desired for plotting. It is shown
            here on two lines (with a Carriage Return)
            for convenience only.

SD4,18;FI15;SS:         Use the SD command to designate an
            18-point font from within HP-GL/2 mode;
            then select the PCL font with font ID
            number of 15 as the primary font. Then
            select the primary font for printing.

LBLaserJetPrinters#;    Print “LaserJet Printers” in the newly
            selected font.
<Esc>%0A                Enter the PCL mode.
<Esc>E      Send a reset to end the job and eject the
            page.
<!-- PDF page 300 -->

Figure 23-30

Table 23-29

Related Commands                              Group

AD, Alternate Font Definition                 The Character Group

LB, Label

SA, Select Alternate Font

SD, Standard Font Definition

SS, Select Standard Font
<Esc>(#X, Select Primary Font by ID #         PCL Commands
<Esc>)#X, Select Secondary Font by ID #
<Esc>)*c#D, Assign Font ID
<Esc>)*c6F, Font Control, Copy Assign
