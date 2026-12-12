import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from '/Users/user/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const root='/Users/user/Documents/CS5187/Project';
const build=root+'/.slides-build/final-video-20261122';
const ppt=await PresentationFile.importPptx(await FileBlob.load(root+'/正式提交物/CS5187_Project_Presentation_YuXXXX_XXXX.pptx'));
if(ppt.slides.items.length!==12) throw Error('Unexpected slide count');
for(let i=0;i<12;i++){
 const blob=await ppt.export({slide:ppt.slides.items[i],format:'png',scale:1.5});
 await fs.writeFile(`${build}/slide-${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await blob.arrayBuffer()));
 console.log(`Rendered slide ${i+1}`);
}
