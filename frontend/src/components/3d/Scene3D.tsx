import { useRef } from 'react';

import { Canvas, useFrame } from '@react-three/fiber';

import { Float, Sparkles } from '@react-three/drei';

import * as THREE from 'three';

/* =====================================
   NETWORK NODE POSITIONS
===================================== */

const nodes: [number, number, number][] = [
  [-2.1, 0.8, 0],
  [-1.5, -1.2, 0.4],
  [-0.7, 1.7, -0.5],
  [0.8, 1.5, 0.2],
  [1.9, 0.8, -0.3],
  [2.1, -0.7, 0.2],
  [0.8, -1.6, -0.4],
  [-1.2, -1.8, -0.2],
];

/* =====================================
   CONNECTING NETWORK LINES
===================================== */

function NetworkLines() {
  const positions = [
    ...nodes[0], ...nodes[1],
    ...nodes[0], ...nodes[2],
    ...nodes[1], ...nodes[2],
    ...nodes[2], ...nodes[3],
    ...nodes[3], ...nodes[4],
    ...nodes[4], ...nodes[5],
    ...nodes[5], ...nodes[6],
    ...nodes[6], ...nodes[7],
    ...nodes[7], ...nodes[1],
    ...nodes[0], ...nodes[3],
    ...nodes[2], ...nodes[7],
    ...nodes[3], ...nodes[6],
  ];

  const geometry = new THREE.BufferGeometry();

  geometry.setAttribute(
    'position',
    new THREE.Float32BufferAttribute(positions, 3)
  );

  return (
    <lineSegments geometry={geometry}>
      <lineBasicMaterial
        color="#8B263D"
        transparent
        opacity={0.55}
      />
    </lineSegments>
  );
}

/* =====================================
   FLOATING NETWORK NODES
===================================== */

function NetworkNodes() {
  return (
    <>
      {nodes.map((position, index) => (
        <Float
          key={index}
          speed={1.5 + index * 0.1}
          rotationIntensity={0.3}
          floatIntensity={0.5}
        >
          <mesh position={position}>
            <sphereGeometry args={[0.055, 16, 16]} />

            <meshStandardMaterial
              color="#D8B7A0"
              emissive="#8B263D"
              emissiveIntensity={2}
              roughness={0.25}
            />
          </mesh>
        </Float>
      ))}
    </>
  );
}

/* =====================================
   CENTRAL HOLOGRAPHIC CORE
===================================== */

function FloatingCore() {
  const groupRef = useRef<THREE.Group>(null);

  useFrame((state, delta) => {
    if (!groupRef.current) return;

    groupRef.current.rotation.y += delta * 0.18;

    groupRef.current.rotation.x = THREE.MathUtils.lerp(
      groupRef.current.rotation.x,
      state.pointer.y * 0.15,
      0.03
    );

    groupRef.current.rotation.z = THREE.MathUtils.lerp(
      groupRef.current.rotation.z,
      -state.pointer.x * 0.15,
      0.03
    );
  });

  return (
    <group ref={groupRef}>

      {/* CENTRAL WIREFRAME */}
      <Float
        speed={1.5}
        rotationIntensity={0.5}
        floatIntensity={0.5}
      >
        <mesh>
          <icosahedronGeometry args={[1.05, 2]} />

          <meshStandardMaterial
            color="#B14A62"
            metalness={0.8}
            roughness={0.2}
            wireframe
            emissive="#5B1728"
            emissiveIntensity={0.7}
          />
        </mesh>
      </Float>

      {/* INNER CORE */}
      <mesh>
        <sphereGeometry args={[0.42, 48, 48]} />

        <meshStandardMaterial
          color="#8B263D"
          emissive="#8B263D"
          emissiveIntensity={2.5}
          metalness={0.6}
          roughness={0.2}
        />
      </mesh>

      {/* OUTER ORBIT */}
      <mesh rotation={[1.1, 0.4, 0.3]}>
        <torusGeometry args={[1.65, 0.018, 16, 120]} />

        <meshStandardMaterial
          color="#D8B7A0"
          emissive="#D8B7A0"
          emissiveIntensity={1.4}
        />
      </mesh>

      {/* SECOND ORBIT */}
      <mesh rotation={[0.5, 1.2, 0]}>
        <torusGeometry args={[1.9, 0.014, 16, 120]} />

        <meshStandardMaterial
          color="#B14A62"
          emissive="#8B263D"
          emissiveIntensity={2}
        />
      </mesh>

      {/* THIRD ORBIT */}
      <mesh rotation={[1.5, 0.2, 0.8]}>
        <torusGeometry args={[2.15, 0.009, 16, 120]} />

        <meshStandardMaterial
          color="#8B263D"
          emissive="#8B263D"
          emissiveIntensity={1.5}
        />
      </mesh>

    </group>
  );
}

/* =====================================
   ROTATING NETWORK SYSTEM
===================================== */

function NetworkSystem() {
  const groupRef = useRef<THREE.Group>(null);

  useFrame((_, delta) => {
    if (!groupRef.current) return;

    groupRef.current.rotation.y += delta * 0.035;
  });

  return (
    <group ref={groupRef}>
      <NetworkLines />
      <NetworkNodes />
    </group>
  );
}

/* =====================================
   SCENE CONTENT
===================================== */

function SceneContent() {
  return (
    <>
      <ambientLight intensity={0.6} />

      <pointLight
        position={[3, 3, 4]}
        intensity={25}
        color="#8B263D"
      />

      <pointLight
        position={[-3, -2, 2]}
        intensity={18}
        color="#D8B7A0"
      />

      <pointLight
        position={[0, 0, -3]}
        intensity={10}
        color="#B14A62"
      />

      <FloatingCore />

      <NetworkSystem />

      {/* HOLOGRAPHIC PARTICLES */}
      <Sparkles
        count={140}
        scale={7}
        size={2}
        speed={0.35}
        color="#D8B7A0"
      />

      <Sparkles
        count={65}
        scale={5}
        size={3}
        speed={0.2}
        color="#B14A62"
      />
    </>
  );
}

/* =====================================
   MAIN 3D COMPONENT
===================================== */

export default function Scene3D() {
  return (
    <div className="h-full w-full" aria-hidden="true">

      <Canvas
        camera={{
          position: [0, 0, 7],
          fov: 45,
        }}
        dpr={[1, 1.5]}
        gl={{
          alpha: true,
          antialias: true,
        }}
      >
        <SceneContent />
      </Canvas>

    </div>
  );
}