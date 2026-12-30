# Common Group Codes for Objects

> AutoCAD 2012 DXF Reference, Chapter 7 "OBJECTS Section"; PDF pages 168-168 (printed pages 160-160).

<!-- PDF page 168 (printed 160) -->

                The following table shows group codes that apply to virtually all nongraphical
                objects. When you refer to a table of group codes by object type, a list of codes
                associated with a specific object, keep in mind that the codes shown here can
                also be present. Some of the group codes are included with an object only if
                the object has nondefault values for those group code properties. For
                information about abbreviations and formatting used in this table, see
                Formatting Conventions in This Reference on page 2.

Common object group codes
Group code        Description

0                 Object type

5                 Handle

102               Start of application-defined group “{application_name” (optional)

application-      Codes and values within the 102 groups are application defined (optional)
defined codes

102               End of group, “}” (optional)

102               “{ACAD_REACTORS” indicates the start of the AutoCAD persistent reactors group. This group
                  exists only if persistent reactors have been attached to this object (optional)

330               Soft-pointer ID/handle to owner dictionary (optional)

102               End of group, “}” (optional)

102               “{ACAD_XDICTIONARY” indicates the start of an extension dictionary group. This group exists
                  only if persistent reactors have been attached to this object (optional)

360               Hard-owner ID/handle to owner dictionary (optional)

102               End of group, “}” (optional)

330               Soft-pointer ID/handle to owner object
