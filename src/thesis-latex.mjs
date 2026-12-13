// KaTeX 0.19.1 from npm, minified with esbuild 0.27.4. See vendor/katex-LICENSE.txt.
import katex from "./vendor/katex-0.19.1.mjs";

// MathML is shared by the browser and the printed report. Each expression
// retains its source in the standard application/x-tex annotation.
export function renderThesisLatex(source, displayMode=false){
 const math=katex.renderToString(source,{
  output:"mathml",displayMode,throwOnError:true,strict:"error",
  trust:false,maxExpand:250,maxSize:20
 });
 // Compose Spanish accents in text runs. Keep mathematical accents such as
 // \hat{x} on identifiers and the original TeX annotation.
 const accents={"ˊ":"\u0301","˜":"\u0303","¨":"\u0308"};
 return math.replace(/<mover accent="true"><mtext>([A-Za-zı])<\/mtext><mo>([ˊ˜¨])<\/mo><\/mover>/g,
  (_,letter,accent)=>"<mtext>"+((letter==="ı"?"i":letter)+accents[accent]).normalize("NFC")+"</mtext>"
 ).replace(/<\/mtext><mtext>/g,"");
}
