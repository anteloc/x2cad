# SD, Standard Font Definition

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 312-317.

<!-- PDF page 312 -->

Defines the standard font and its characteristics: symbol set, font
spacing, pitch, height, posture, stroke weight, and typeface.

         SD kind,value...[,kind,value;]

or

         SD [;]

Parameter         Format        Functional Range             Default
kind              clamped       1 to 7                       no default
                  integer

value             clamped       kind dependent*              kind dependent*
                  real

* Refer to the table following the parameter descriptions.
<!-- PDF page 313 -->

-  No Parameters— Defaults the standard font characteristics.
-  Kind— Specifies the characteristic for which you are setting a
value.

Table 23-39

Kind     Characteristic     Default Value        Description
1    Symbol Set         277                  Roman-8

2    Font Spacing       0                    fixed spacing

3    Pitch              9                    characters per inch

4    Height             11.5                 font point size

5    Posture            upright              upright

6    Stroke Weight      0                    medium

7    Typeface           48                   Stick (fixed vector)

-  Value— Defines the properties of the characteristic specified by
the kind parameter.

Note   When selecting fonts, the different characteristics (symbol set,
spacing, pitch, etc.) are prioritized as shown in the table above, with
symbol set being the highest priority and typeface being the lowest.
The font selection priority is the same for HP-GL/2 as for PCL font
selection. For more information about the priority of font
characteristics, see the “Font Selection by Characteristic” discussion
in Chapter 8.

The following tables list the kind parameters with their associated
values (note that these tables are also valid for the AD [Alternate Font
Definition] command):

### Kind 1: Symbol Set

The symbol set characteristic defines the set of characters to be used
in the alternate font. For a complete list of symbol set values, refer to
Appendix C of the PCL 5 Comparison Guide.
<!-- PDF page 314 -->

Note          Stick font is available only in ASCII, Roman-8, and Roman Extension
symbol sets.

### Kind 2: Font Spacing

The font spacing characteristic defines whether the spacing is fixed
(all characters occupying an equal horizontal space) or proportional
(each character occupying a space proportional to its size). Refer to
“Using Fonts” in the beginning of this chapter.

Table 23-40 Kind 2: Font Spacing Values

Font SpacingValue        Description
0                        fixed spacing (default)

1                        proportional spacing

### Kind 3: Pitch

The pitch characteristic is a horizontal measurement defining the
number of characters-per-inch for fixed-spaced fonts.

Note          When selecting proportional fonts, do not include pitch in the font
definition command (SD or AD).

Table 23-41 Kind 3: Pitch Values

Pitch Values              Description

0 to 32 767.9999          characters per inch (default: 9)

Fixed-spaced fonts depend on pitch to determine character size.
Proportional fonts ignore pitch. Note that with the SD and AD
command you cannot create tall, skinny characters or short, wide
characters; the character aspect ratio is preserved unless an SI or
SR command overrides it.
<!-- PDF page 315 -->

       Kind 4: Height
       For proportional fonts, the height characteristic defines the font point
       size (the height of the character cell). (Fixed-spaced fonts ignore
       height; the point size is calculated using the font pitch.) There are
       approximately 72 points in an inch. Note that with the font definition
       command (SD or AD)., you cannot create tall, skinny characters or
       short, wide characters; the character aspect ratio is preserved.

       Table 23-42 Kind 4: Height Values

       Height Values                        Description

       0 to 32 767.9999                     font point size (default: 11.5)

       Kind 5: Posture
       Posture defines the character’s vertical posture. The default posture
       is upright.

       Table 23-43 Kind 5: Posture Values

       Posture Values                       Description

       0                                    Upright (Default)

       1                                    Italic

       2                                    Alternate Italic

       Kind 6: Stroke Weight
       The stroke weight characteristic defines the line thickness used in the
       font’s design. The default stroke weight is medium. When relative
       sizing is in effect, changes in P1 and P2 cause the relative stroke
       weight to change in relation to the change in P1/P2. If the aspect ratio
       of the P1/P2 rectangle is maintained as P1 and P2 are moved, a
       medium stroke weight font still looks “medium” after it is enlarged or
       reduced.

Note   Available stroke weights are the same as those available within PCL.
<!-- PDF page 316 -->

Table 23-44 Kind 6: Stroke Weight Values

Stroke WeightValue            Description

-7                            Ultra Thin
-6                            Extra Thin

-5                            Thin

-4                            Extra Light

-3                            Light
-2                            Demi Light

-1                            Semi Light

0                             Medium, Book or Text

1                             Semi Bold

2                             Demi Bold

3                             Bold
4                             Extra Bold

5                             Black

6                             Extra Black
7                             Ultra Black

9999                          Stick font only1
1. When the Stick font (typeface 48) is selected, the value 9999 renders it using the
   current pen width.

Kind 7: Typeface
The typeface characteristic selects the font’s design style, which gives
the font its distinctiveness. Typefaces can only be printed if the printer
has access to them; if they are internal fonts, are soft fonts that are
downloaded to the printer, or if they reside in a font cartridge or SIMM
that is plugged into the printer. PCL 5 LaserJet printers have at least
three internal scalable typefaces: Univers (4148), CG Times (4101),
and the Stick font (48). (For more information about the printer’s
internal fonts, refer to Chapter 2 of the PCL 5 Comparison Guide.)
<!-- PDF page 317 -->

     Example:Using the SD Command
     The following example shows the SD command used to designate a
     25-point Univers Bold font in the ASCII symbol set (use the Select
     Standard Font (SS) command to select this font after it is designated):

     Note that the pitch parameter is missing in the above command
     because the designated font is proportionally spaced.

     Table 23-45

     Related Commands                    Group

     AD, Alternate Font Definition       The Character Group

     DT, Define Label Terminator

     FI, Select Primary Font

     FN, Select Secondary Font

     LB, Label

     SA, Select Alternate Font

     SI, Absolute Character Size

     SR, Relative Character Size

     SS, Select Standard Font
