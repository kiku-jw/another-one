import React from 'react';
import {registerRoot,Composition} from 'remotion';
import {Verse} from './Verse';
import {Making} from './Making';
const main={width:1920,height:1080,fps:24};
const Root:React.FC=()=> <>
 <Composition {...main} id="Verse" durationInFrames={130} component={Verse}/>
 <Composition {...main} id="Making" durationInFrames={576} component={Making}/>
</>;
registerRoot(Root);
