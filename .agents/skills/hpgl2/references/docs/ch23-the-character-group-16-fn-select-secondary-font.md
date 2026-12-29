# FN, Select Secondary Font

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 300-303.

<!-- PDF page 300 -->

This command allows any accessible font that has been assigned a
font ID number to be selected as the secondary (alternate) font (the
font characteristics are assigned to the secondary font). The font must
be accessible to the printer as either a resident font, a downloaded
font, or a loaded cartridge font. To be selected, the font must have
been previously assigned a font ID number in PCL mode. Also, the
FN command must be accompanied by an AD command specifying
the font’s point size (see the “Using the FI Command” example).

          FN font_ID[;]

Parameter        Format         Functional Range      Default

font_ID          integer        0 to 32767            no default
<!-- PDF page 301 -->

When the printer receives this command and the requested font is
present, the secondary font characteristics are set to those of the
requested font. If the selected font is proportionally spaced, the pitch
characteristic is not changed.

Notes   This command does not select the font for label printing if you are
currently using the standard font.

The FI and FN commands implicitly change the value of SB. For
example, if SB = 0 and FI selects a bitmap font, SB is set to 1. This
affects the performance of certain HP-GL/2 commands. Refer to
SB command later in this chapter.

### Example: Using the FN Command

The following example demonstrates assigning a font ID number from
within PCL mode, entering HP-GL/2 mode, using the FN command to
select that font, and printing a short line of text.

Table 23-30 Example: Using the FN Command
<Esc>E                    Reset the printer.
<Esc>*c28D                Specify a font ID number of 28.
<Esc>(s1p18v0s3b4148T     Select an 18-point Univers Bold font as the
                          primary font.
<Esc>*c6F                 Assign the currently selected font as a
                          temporary font with the current ID number
                          (28).
<Esc>%0B                  Enter HP-GL/2 mode.

IN;                       Initialize HP-GL/2 mode.

SP1;                      Select pen number 1. Even though there is
                          no physical pen, the SP command must
                          be used to enable printing.
PA1500,1500;              Move to location (1500,1500).

DT#;                      Define “#” as a label terminator
                          (non-printing).
<!-- PDF page 302 -->

Table 23-30 Example: Using the FN Command

LBLaserJetPrinters       Print “LaserJet Printers” in the currently
CR-LF#;                  selected font, which is the default Stick
                         font; Carriage Return/Line Feed.

AD4,18;FN28;SA;         Use the AD command to designate an
                        18-point font from within HP-GL/2 mode;
                        then assign the PCL font with font ID
                        number of 28 as the secondary font. Then
                        select the font.

LBLaserJetPrinters#;     Print “LaserJet Printers” in the newly
                         selected font.
<Esc>%0A                 Enter the PCL mode.
<Esc>E                   Send a reset to end the job and eject the
                         page.

Figure 23-31

Table 23-31

Related Commands                            Group

AD, Alternate Font Definition               The Character Group

LB, Label

SA, Select Alternate Font

SD, Standard Font Definition

SS, Select Standard Font
<!-- PDF page 303 -->

Table 23-31
    <Esc>*c#D, Font ID (assign)                    PCL Commands
    <Esc>*c6F, Font Control, Copy Assign
    <Esc>(#X, Designate Font # as Primary
    <Esc>)#X, Designate Font # as Secondary
