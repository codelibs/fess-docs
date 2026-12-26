=======
Storage
=======

Overview
========

On the storage page, you can manage files on Amazon S3, Google Cloud Storage, or S3-compatible storage (such as shelfgate).

Management Operations
=====================

Object Storage Server Configuration
------------------------------------

Open the [Storage] tab of [System > General] and configure the following items according to your storage type.
The [System > Storage] menu appears once a bucket is set and an endpoint is set (or the type is GCS).

|image0|

Common Settings
~~~~~~~~~~~~~~~

- Type: Storage type (Auto/S3/GCS)
- Bucket: The bucket name to manage

S3 Settings
~~~~~~~~~~~

- Endpoint: S3 endpoint (uses AWS default if blank)
- Access Key: AWS access key
- Secret Key: AWS secret key
- Region: AWS region

.. note::
   Amazon S3 and S3-compatible storage support comes from the ``fess-storage-s3`` plugin, which
   is not part of the distribution. Install it from the System > Plugin page in the
   administration screen, or with ``bin/fess-setup install plugin fess-storage-s3``.
   The "Auto" type also resolves to S3 when the endpoint is blank.

GCS Settings
~~~~~~~~~~~~

- Endpoint: GCS endpoint (uses Google Cloud default if blank)
- Project ID: Google Cloud project ID
- Credentials Path: Service account credentials JSON file path

.. note::
   Google Cloud Storage support comes from the ``fess-storage-gcs`` plugin, which is not part of
   the distribution. Install it from the System > Plugin page in the administration screen,
   or with ``bin/fess-setup install plugin fess-storage-gcs``.

S3-Compatible Storage Settings
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Endpoint: The endpoint URL of the storage server (e.g. ``http://shelfgate01:9000``)
- Access Key: The access key of the storage server
- Secret Key: The secret key of the storage server

`shelfgate <https://github.com/codelibs/shelfgate>`__ is an S3-compatible storage
server that stores objects as plain files. With Docker, ``compose-shelfgate.yaml`` starts it
together with |Fess| and with these items already set. See :doc:`../install/install-docker`.


Display Method
--------------

To open the object list page shown below, click [System > Storage] in the left menu.

|image1|


Name
~~~~

The file name of the object.


Size
~~~~

The size of the object.


Last Modified
~~~~~~~~~~~~~

The last modified date and time of the object.

Download
--------

You can download the object by clicking the Download button.


Delete
------

You can delete the object by clicking the Delete button.


Upload
------

You can open the file upload window by clicking the Upload button in the upper right.


Create Folder
-------------

You can open the folder creation window by clicking the folder icon to the right of the path display. Note that you cannot create empty folders.


.. |image0| image:: ../../../resources/images/en/15.10/admin/general-12.png
.. |image1| image:: ../../../resources/images/en/15.10/admin/storage-1.png

