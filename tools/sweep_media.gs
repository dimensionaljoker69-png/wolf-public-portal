// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
function sweepMediaToMasterFolders() {
  const DRY_RUN = true; // Set to false when ready to actually move files
  const PIC_FOLDER_NAME = "All_Pictures";
  const VID_FOLDER_NAME = "All_Videos";

  const picFolder = getOrCreateRootFolder_(PIC_FOLDER_NAME);
  const vidFolder = getOrCreateRootFolder_(VID_FOLDER_NAME);

  const picId = picFolder.getId();
  const vidId = vidFolder.getId();

  const query = "trashed = false and 'me' in owners and (mimeType contains 'image/' or mimeType contains 'video/')";
  const files = DriveApp.searchFiles(query);

  let movedPics = 0;
  let movedVids = 0;
  let skipped = 0;

  while (files.hasNext()) {
    const file = files.next();
    const mime = file.getMimeType();
    const targetFolder = mime.startsWith("image/") ? picFolder : vidFolder;
    const targetId = mime.startsWith("image/") ? picId : vidId;

    const parents = file.getParents();
    let alreadyInTarget = false;
    while (parents.hasNext()) {
      if (parents.next().getId() === targetId) {
        alreadyInTarget = true;
        break;
      }
    }

    if (alreadyInTarget) {
      skipped++;
      continue;
    }

    if (DRY_RUN) {
      Logger.log(`[DRY RUN] Would move (${mime}): ${file.getName()} -> ${targetFolder.getName()}`);
    } else {
      file.moveTo(targetFolder);
      Logger.log(`[MOVED] (${mime}): ${file.getName()} -> ${targetFolder.getName()}`);
    }

    if (mime.startsWith("image/")) movedPics++;
    else movedVids++;
  }

  Logger.log(`Summary | Pics: ${movedPics} | Vids: ${movedVids} | Already organized: ${skipped} | DRY_RUN=${DRY_RUN}`);
}

function getOrCreateRootFolder_(name) {
  const folders = DriveApp.getRootFolder().getFoldersByName(name);
  if (folders.hasNext()) return folders.next();
  return DriveApp.getRootFolder().createFolder(name);
}
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
