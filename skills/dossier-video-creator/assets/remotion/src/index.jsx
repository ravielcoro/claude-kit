import React from 'react';
import {registerRoot, Composition} from 'remotion';
import '@fontsource/special-elite';
import '@fontsource/courier-prime/700.css';
import '@fontsource/bangers';
import {Dossier} from './Dossier.jsx';
import {HQ} from './HQ.jsx';

const Root = () => (
  <>
    <Composition id="Dossier" component={Dossier} width={1080} height={1920} fps={30} durationInFrames={300}
    defaultProps={{brand: 'DOSSIÊ', total: 300, scenes: []}}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, props.total)})} />
    <Composition id="HQ" component={HQ} width={1080} height={1920} fps={30} durationInFrames={300}
    defaultProps={{brand: 'DOSSIÊ', total: 300, scenes: []}}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, props.total)})} />
  </>
);
registerRoot(Root);
