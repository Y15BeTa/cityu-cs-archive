import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {FileBlob,PresentationFile} from '/Users/user/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const root='/Users/user/Documents/CS5187/Project';
const skill='/Users/user/.codex/plugins/cache/openai-primary-runtime/presentations/26.1118.11504/skills/presentations';
const src=path.join(root,'slides/CS5187_Project_YuXXXX.pptx');
const candidate=path.join(root,'.slides-build/review-fixes-20261122/candidate.pptx');
const {finalizePresentation}=await import(path.join(skill,'container_tools/artifact_tool_utils.mjs'));
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:path.join(root,'.slides-build/review-fixes-20261122/final/validated.pptx'),pythonExecutable:'/Users/user/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12191695,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','12'],explicitTotalSlideCount:12,requiredNativeTableOwnerSlides:[12],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'reference',families:['Calibri'],referencePath:src,referenceSha256:createHash('sha256').update(await fs.readFile(src)).digest('hex')},verifyArtifactToolImport:true,receiptPath:path.join(root,'.slides-build/review-fixes-20261122/validation.json')});
console.log(JSON.stringify(result));
const p=await PresentationFile.importPptx(await FileBlob.load(candidate));
for(let i=0;i<12;i++){
 const blob=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(root,'.slides-build/review-fixes-20261122',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
console.log('Rendered all 12 slides.');
