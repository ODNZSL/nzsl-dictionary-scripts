# nzsl-scripts

This repository holds scripts that are useful for the creation of the NZSL
Android and iOS applications.

## Quick access to assets

The assets and data files used by the NZSL Dictionary applications are built
monthy by a scheduled workflow. If you are after these assets and are not
interested in the absolute latest data, you can download these files without
having to wait for them to build from the
[Releases](https://github.com/odnzsl/nzsl-dictionary-scripts/releases) tab.

## Releasing

Sign data is released by the [`release`](.github/workflows/release.yml) Github
Action, which updates the dictionary data used by
[NZSL Share](https://nzslshare.nz) and the [NZSL Dictionary](https://nzsl.nz),
and provides the assets that are bundled into the NZSL Android and iOS
applications.

This workflow runs monthly, and can be run manually by repository
administrators.

When run manually, it takes two inputs:

- `environment`: where the database is released to
  - `Prerelease`: the UAT environments of our apps. Includes signs tagged
    `web ready: check` in Signbank, so they can be checked before being made
    generally available
  - `Production`: the live NZSL Share and NZSL Dictionary sites. Only includes
    signs that are public in Signbank
- `release_assets`: also create a Github release of the native app assets. Only
  applies to `Production`. This processes all sign illustrations, and takes
  around 1.5 to 2 hours rather than a couple of minutes

| Run                                     | Database released to | Native app assets released |
| --------------------------------------- | -------------------- | -------------------------- |
| Manual, `Prerelease`                    | UAT                  | No                         |
| Manual, `Production`                    | Live sites           | No                         |
| Manual, `Production` + `release_assets` | Live sites           | Yes                        |
| Monthly schedule                        | Not released         | Yes                        |

The monthly run does not release the database to the live sites, so changes in
Signbank are only released when someone runs the workflow manually.

### Typical process

When adding new signs:

1. Upload the videos and illustrations to Signbank, and tag the entries as
   `web ready: check`
2. [Run the `release` action](https://github.com/ODNZSL/nzsl-dictionary-scripts/actions/workflows/release.yml)
   for `Prerelease`, and check the signs on UAT
3. If everything looks right, change the tags to `web ready: passed` and make
   the videos public in Signbank
4. [Run the `release` action](https://github.com/ODNZSL/nzsl-dictionary-scripts/actions/workflows/release.yml)
   for `Production`

When updating signs that are already public, update them in Signbank and then
follow steps 2 and 4.

### How it works

- The Heroku applications download the latest sign data from S3 on boot using a
  presigned URL, so releasing the database uploads it to S3 and then restarts
  them
- The S3 bucket, role ARN, and deployment ACL are provisioned by
  https://github.com/odnzsl/nzsl-infrastructure
- `Production` releases attach the SQLite database and .dat file to the build as
  artifacts. `Prerelease` data is not available for download from the build, as
  it includes signs that have not yet been checked
- Native app asset releases are tagged `signbank-<date>`, and the date of the
  latest release is committed to `LATEST_RELEASE_DATE`

Configuration and secrets required for the deployment are managed by
[Ackama](https://ackama.com). If you are a Ackama staff member and require
access, this may be requested by messaging the Codecare team to request accesss
to the appropriate project vault.

## Build - Docker

A Dockerfile is provided in this repository to make it easier to run the
scripts. A Makefile is provided with some very simple commands to build and run
the image.

You can run `make build update_assets` to build the Docker image and then
generate the assets and database files. Expect this process to take between 2
and 4 hours.

## Build - Non-Docker

To build without Docker, there are some dependencies you will need to have
available on your PATH.

### python3

These scripts are written in Python 3 and will not work with Python 2.

If you are using OSX you can install it via

```
brew install python3
```

Debian/Ubuntu users have access to the python3 command.

### Imagemagick

Image compression requires the `mogrify` and `convert` commands from imagemagick

If you are using OSX you can install it via

```
brew install imagemagick
```

Debian/Ubuntu users will need to install it with

```
sudo apt-get install imagemagick
```

### Optipng

Image compression also uses `optipng` as the final step

If you are using OSX you can install it via

```
brew install optipng
```

Debian/Ubuntu users will need to install it with

```
sudo apt-get install optipng
```

## Usage summary

```
cd /path/to/this/repo

python3 ./build-assets-from-signbank.py
```

Expect this process to take between 2 and 4 hours. A valid Signbank user account
is required and may be configured via the following environment variables:

- `DEFAULT_SIGNBANK_HOST`
- `SIGNBANK_USERNAME`
- `SIGNBANK_PASSWORD`

## build-assets-from-signbank.py

This is a holistic script that performs all the steps needed to get all the
necessary assets from the NZSL Signbank server. It does a number of steps:

- Step 1: Fetching the latest signs from Signbank
- Step 2: Fetching images from Signbank
- Step 3: Rename all images to meet Android requirements
- Step 4: Write out nzsl.dat for Android
- Step 5: Write out sqlite nzsl.db for iOS
- Step 6: Merge images together into one folder
- Step 6a: Generate search thumbnails
- Step 6b: Shrink images for distribution
- Step 7: Cleanup (optional, requires -c flag)

At the end of this process, you will find pictures (diagrams + search
thumbnails), in the 'assets/` folder, and the application databases in
'nzsl.dat' and 'nzsl.db'. The content of the two data files is the same, but
they represent the data in different formats.

This script can be passed the following options:

- `--skip-assets`: The sign data will be extracted, but not assets. This
  substantially speeds up the export process, much of which is concerned with
  image resizing and transformation.
- `--cleanup`: Remove the exported files as soon as the script completes
- `--prerelease`: Export signs that are in the web-ready: check stage. This is
  determined by the `SIGNBANK_WEB_READY_TAG_ID` environmnent variable.

## signbank.py

Helper functions to interact with Signbank, DSRU's editorial system for managing
the dictionary.

## image_processing.py

Helper functions to resize, compress and otherwise transform sign illustrations
for app use.

## freelex.py

Helper functions to interact with freelex and modify the files on the local file
system. Deprecated and unused, this file is kept for historical reference only.

## build-assets-from-freelex.py

Prior extraction script for the previous NZSL editorial system, Freelex.
Deprecated and unused, this file is kept for historical reference only.
