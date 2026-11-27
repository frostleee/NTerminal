"""Export portable protobuf neural networks; Swift runtime compiles on target Mac."""
import json
from pathlib import Path
import numpy as np
import coremltools as ct
from coremltools.models import datatypes
from coremltools.models.neural_network import NeuralNetworkBuilder
HERE=Path(__file__).parent
OUT=HERE.parents[1]/'Sources/NeuralCore/Resources/Models'
def main():
    weights=np.load(HERE/'weights.npz'); metadata=json.loads((OUT/'metadata.json').read_text())
    for kind in ['command','error','intent','risk','embedding']:
        W=weights[kind+'_W']; b=weights[kind+'_b'] if kind!='embedding' else np.zeros(W.shape[0],dtype=np.float32)
        builder=NeuralNetworkBuilder([('features',datatypes.Array(W.shape[1]))],[('scores',datatypes.Array(W.shape[0]))],disable_rank5_shape_mapping=True)
        builder.add_inner_product(name='learned_projection', W=W, b=b, input_channels=W.shape[1],output_channels=W.shape[0],has_bias=True,input_name='features',output_name='logits' if kind!='embedding' else 'scores')
        if kind!='embedding': builder.add_softmax_nd(name='probabilities',input_name='logits',output_name='scores',axis=0)
        builder.spec.description.metadata.shortDescription='Neural Terminal experimental '+kind+'; authored synthetic corpus; CC0-1.0'
        builder.spec.description.metadata.versionString=metadata['modelVersion']
        builder.spec.description.metadata.license='CC0-1.0'
        ct.utils.save_spec(builder.spec,str(OUT/(kind+'.mlmodel')))
        print(kind, (OUT/(kind+'.mlmodel')).stat().st_size)
if __name__=='__main__': main()
