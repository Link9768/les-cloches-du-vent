// GLB de Blender → glTF au format JSON (tampon en base64), quantifié et compressé par EXT_meshopt_compression.
// L'hébergeur ne sert que des types texte/image courants ; le décodeur est en JavaScript pur, sans WebAssembly.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { quantize, prune, weld, reorder } from '@gltf-transform/functions'; import { MeshoptEncoder } from 'meshoptimizer';
import { writeFileSync } from 'fs';
await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder }); const dir = process.argv[2];
await Promise.all(process.argv.slice(3).map(async n => {
  const d = await io.read(`${dir}/${n}.glb`); await d.transform(weld(), quantize({ quantizePosition: n.startsWith('world') ? 16 : 14, quantizeNormal: 9, quantizeColor: 12, quantizeTexcoord: 12 }), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder, target: 'size' }));
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const b = Buffer.from(await io.writeBinary(d)), jl = b.readUInt32LE(12), json = JSON.parse(b.subarray(20, 20 + jl).toString()), bin = b.subarray(20 + jl + 8);
  json.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.toString('base64'); const s = JSON.stringify(json); writeFileSync(`${dir}/${n}.json`, s); console.log(n, b.length >> 10, 'Ko →', s.length >> 10, 'Ko');
}));
