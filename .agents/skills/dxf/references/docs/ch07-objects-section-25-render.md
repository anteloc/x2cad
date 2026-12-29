# RENDER

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 201-206 (printed pages 193-198).

<!-- PDF page 201 (printed 193) -->

             Render related group codes.

### RENDERENVIRONMENT

             The following group codes are used by RENDERENVIRONMENT objects. In
             addition to the group codes described here, see Common Group Codes for
             Objects on page 160. For information about abbreviations and formatting used
             in this table, see Formatting Conventions in This Reference on page 2.

RENDERENVIRONMENT group codes
Group code    Description

0             Object name (RENDERENVIRONMENT)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary. For a RENDERENVIRONMENT object, this is always
              the ACAD_RENDER_ENVIRONMENT entry of the named object dictionary

102           End of persistent reactors group; always “}”

100           Subclass marker (AcDbRenderEnvironment)

90            Class version 1

290           Fog enabled flag; 1 if enabled

290           Fog in background flag; 1 if enabled
<!-- PDF page 202 (printed 194) -->

RENDERENVIRONMENT group codes
Group code       Description

280, 280, 280    Fog color; Red, green, and blue channel values

40, 40           Fog density; Near and Far density as a percentage

40, 40           Near and Far distance as a percentage of the distance between the camera and the far clipping
                 plane

290              Environment image flag

1                Environment image file name (can be blank if the previous flag is 0)

### MENTALRAYRENDERSETTINGS

                The following group codes are used by MENTALRAYRENDERSETTINGS objects.
                In addition to the group codes described here, see Common Group Codes for
                Objects on page 160. For information about abbreviations and formatting used
                in this table, see Formatting Conventions in This Reference on page 2.

MENTALRAYRENDERSETTINGS group codes
Group code       Description

0                Object name (MENTALRAYRENDERSETTINGS)

5                Handle

102              Start of persistent reactors group; always “{ACAD_REACTORS”

330              Soft-pointer ID/handle to owner dictionary

102              End of persistent reactors group; always “}”

100              Subclass marker (AcDbRenderSettings)

90               Class version 1

1                Render preset name

290              Render materials flag
<!-- PDF page 203 (printed 195) -->

MENTALRAYRENDERSETTINGS group codes
Group code       Description

90               Texture sampling quality

290              Render back-faces flag

290              Render shadows flag

1                Preview image file name(can be blank)

100              Subclass marker (AcDbMentalRayRenderSettings)

90               Class version 1

90               Sampling rate (minimum)

90               Sampling rate (maximum)

70               Sampling filter type
                 0 = Box
                 1 = Triangle
                 2 = Gauss
                 3 = Mitchell
                 4 = Lanczos

40, 40           Filter width, height

40, 40, 40, 40   Sampling contrast color; Red, green, blue, and alpha channel values

70               Shadow mode
                 0 = Simple
                 1 = Sort
                 2 = Segment

290              Shadow map flag; applies only to lights using mapped shadows

290              Ray tracing flag

90, 90, 90       Ray tracing depth for reflections, refractions, and maximum depth

290              Global illumination flag
<!-- PDF page 204 (printed 196) -->

MENTALRAYRENDERSETTINGS group codes
Group code   Description

90           Photons/sample count

290          Global illumination radius flag

40           Global illumination sample radius

90           Photons per light

90, 90, 90   Global illumination photo trace depth for reflections, refractions, and maximum depth

290          Final gather flag

90           Final gather ray count

290, 290     Final gather minimum and maximum radius flags

290          Final gather pixels flag

40, 40       Final gather minimum and maximum sample radius

40           Luminance scale (energy multiplier)

70           Diagnostic mode
             0 = Off
             1 = Grid
             2 = Photon
             4 = BSP

70           Diagnostic Grid mode
             0 = Object
             1 = World
             2 = Camera

40           Grid size

70           Diagnostic Photon mode
             0 = Density
             1 = Irradiance

70           Diagnostic BSP mode
<!-- PDF page 205 (printed 197) -->

MENTALRAYRENDERSETTINGS group codes
Group code    Description
              0 = Depth
              1 = Size

290           Export MI statistics flag

1             MI statistics file name (can be blank)

90            Tile size

70            Tile order
              0 = Hilbert
              1 = Spiral
              2 = Left to right
              3 = Right to left
              4 = Top to bottom
              5 = Bottom to top

90            Memory limit

### RENDERGLOBAL

             The following group codes are used by RENDERGLOBAL objects. In addition
             to the group codes described here, see Common Group Codes for Objects on
             page 160. For information about abbreviations and formatting used in this
             table, see Formatting Conventions in This Reference on page 2.

RENDERGLOBAL group codes
Group code    Description

0             Object name (RENDERGLOBAL)

5             Handle

102           Start of persistent reactors group; always “{ACAD_REACTORS”

330           Soft-pointer ID/handle to owner dictionary. For a RENDERGLOBAL object, this is always the
              ACAD_RENDER_GLOBAL entry of the named object dictionary

102           End of persistent reactors group; always “}”
<!-- PDF page 206 (printed 198) -->

RENDERGLOBAL group codes
Group code    Description

100           Subclass marker (AcDbRenderGlobal)

90            Class version 2

90            Render procedure:
              0 = View
              1 = Crop
              2 = Selection

90            Render destination
              0 = Render Window
              1 = Viewport

290           Save to file flag

1             Rendered image save file name

90            Image width

90            Image height

290           Predefined presets first flag

290           High info level flag
