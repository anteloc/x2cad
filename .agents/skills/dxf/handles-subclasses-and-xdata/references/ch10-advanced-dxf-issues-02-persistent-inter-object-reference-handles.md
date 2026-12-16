# Persistent Inter-Object Reference Handles

> AutoCAD 2012 DXF Reference, Chapter 10 "Advanced DXF Issues"; PDF pages 249-251 (printed pages 241-243).

<!-- PDF page 249 (printed 241) -->

             A set of group code ranges permits objects to directly specify references to other
             objects within the same drawing/DXF file. Four ranges are provided for the four
             types of reference handles that you can specify:

             ■   Soft-pointer handle

             ■   Hard-pointer handle

                                                                                         241
<!-- PDF page 250 (printed 242) -->

           ■   Soft-owner handle

           ■   Hard-owner handle

                                                                           ®
           These handle types are manifested as entity names in AutoLISP , as ads_name
                                ®
           values in ObjectARX and as like-named classes derived from ObjectARX.
           These values are always maintained in insert, xref, and wblock operations
           such that references between objects in a set being copied are updated to point
           to the copied objects, while references to other objects remain unchanged.
           Also, a group code range for “arbitrary” handles is defined to allow convenient
           storage of handle values that are not converted to entity names and then
           translated in insert, xref, or wblock.

           NOTE If you use 1005 xdata group codes to store handles, they are treated as
           soft-pointer handles, which means that when groups of objects are copied or
           inserted into another drawing, references between the involved objects are
           translated. Although 1005 xdata items are always returned as handles in AutoLISP
           and ObjectARX, all of the reference handle group code ranges are represented as
           “entity names” in AutoLISP and as ads_name structures in ObjectARX.

### Pointer and Ownership References

           A pointer is a reference that indicates usage, but not possession or
           responsibility, for another object. A pointer reference means that the object
           uses the other object in some way, and shares access to it.
           An ownership reference means that an owner object is responsible for the
           objects for which it has an owner handle. Ownership references direct the
           writing of entire DWG and DXF files in a generic manner, such as beginning
           from a few key root objects.
           An object can have any number of pointer references associated with it, but
           it can have only one owner.

### Hard and Soft References

           Hard references, whether they are pointer or owner, protect an object from
           being purged. Soft references do not.
           In AutoCAD, block definitions and complex entities are hard owners of their
           elements. A symbol table and dictionaries are soft owners of their elements.
<!-- PDF page 251 (printed 243) -->

       Polyline entities are hard owners of their vertex and seqend entities. Insert
       entities are hard owners of their attrib and seqend entities.
       When establishing a reference to another object, it is recommended that you
       think about whether the reference should protect an object from the PURGE
       command.

### Arbitrary Handles

       Arbitrary handles are distinct in that they are not translated to
       session-persistent identifiers internally, or to entity names in AutoLISP, and
       so on. They are stored as handles. When handle values are translated in
       drawing-merge operations, arbitrary handles are ignored.
       In all environments, arbitrary handles can be exchanged for entity names of
       the current drawing by means of the handent functions. A common usage of
       arbitrary handles is to refer to objects in external DXF and DWG files.

### 1005 Group Codes

       1005 xdata group codes have the same behavior and semantics as soft pointers,
       which means that they are translated whenever the host object is merged into
       a different drawing. However, 1005 items are not translated to
       session-persistent identifiers or internal entity names in AutoLISP and
       ObjectARX. They are stored as handles.
