"use client";
import { Canvas, useFrame } from "@react-three/fiber";
import {
  OrbitControls,
  ContactShadows,
  Environment,
  Lightformer,
  RoundedBox,
} from "@react-three/drei";
import { useMemo, useRef } from "react";
import * as THREE from "three";
function Profile({
  points,
  depth,
  color,
  position = [0, 0, 0],
  glass = false,
}: {
  points: number[][];
  depth: number;
  color: string;
  position?: [number, number, number];
  glass?: boolean;
}) {
  const shape = useMemo(() => {
    const s = new THREE.Shape();
    points.forEach(([x, y], i) => {
      const prev = points[(i + points.length - 1) % points.length],
        next = points[(i + 1) % points.length];
      const t = 0.12;
      const a = [x + (prev[0] - x) * t, y + (prev[1] - y) * t],
        b = [x + (next[0] - x) * t, y + (next[1] - y) * t];
      if (i === 0) s.moveTo(a[0], a[1]);
      else s.lineTo(a[0], a[1]);
      s.quadraticCurveTo(x, y, b[0], b[1]);
    });
    s.closePath();
    return s;
  }, [points]);
  return (
    <mesh position={position} castShadow receiveShadow>
      <extrudeGeometry
        args={[
          shape,
          {
            depth,
            bevelEnabled: true,
            bevelSegments: 3,
            steps: 1,
            bevelSize: 0.06,
            bevelThickness: 0.06,
          },
        ]}
      />
      <meshPhysicalMaterial
        color={color}
        metalness={glass ? 0.35 : 0.5}
        roughness={glass ? 0.13 : 0.24}
        clearcoat={1}
      />
    </mesh>
  );
}
function Car({
  scanning,
  reduced,
  onInfo,
}: {
  scanning: boolean;
  reduced: boolean;
  onInfo: () => void;
}) {
  const scan = useRef<THREE.Mesh>(null);
  const shield = useRef<THREE.Group>(null);
  useFrame(({ clock }) => {
    if (reduced) return;
    if (scan.current)
      scan.current.position.x = Math.sin(clock.elapsedTime * 0.8) * 2.5;
    if (shield.current)
      shield.current.rotation.y = Math.sin(clock.elapsedTime * 0.4) * 0.14;
  });
  const body = [
    [-2.3, 0.48],
    [-2.23, 0.88],
    [-1.7, 1.03],
    [-0.85, 1.06],
    [0.7, 1.03],
    [2.05, 0.9],
    [2.32, 0.65],
    [2.25, 0.4],
    [-2.1, 0.38],
  ];
  return (
    <group rotation={[0, -0.22, 0]}>
      <Profile
        points={body}
        depth={1.72}
        color="#e4d6b4"
        position={[0, 0, -0.86]}
      />
      <Profile
        points={[
          [-1.43, 1.02],
          [-0.78, 1.67],
          [0.38, 1.7],
          [1.12, 1.01],
        ]}
        depth={1.4}
        color="#383f40"
        position={[0, 0, -0.7]}
        glass
      />
      <RoundedBox
        args={[1.25, 0.06, 1.45]}
        radius={0.03}
        position={[-0.2, 1.72, 0]}
      >
        <meshStandardMaterial color="#d7c6a3" metalness={0.8} roughness={0.2} />
      </RoundedBox>
      {[-1.48, 1.46].map((x) =>
        [-0.93, 0.93].map((z) => (
          <group key={`${x}${z}`} position={[x, 0.43, z]}>
            <mesh rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.42, 0.42, 0.23, 40]} />
              <meshStandardMaterial color="#242628" />
            </mesh>
            <mesh position={[0, 0, z > 0 ? 0.13 : -0.13]}>
              <torusGeometry args={[0.3, 0.035, 8, 40]} />
              <meshStandardMaterial
                color="#d6cba9"
                metalness={1}
                roughness={0.25}
              />
            </mesh>
            {Array.from({ length: 10 }, (_, i) => (
              <mesh
                key={i}
                rotation={[0, 0, (i * Math.PI) / 5]}
                position={[0, 0, z > 0 ? 0.135 : -0.135]}
              >
                <boxGeometry args={[0.035, 0.57, 0.035]} />
                <meshStandardMaterial
                  color="#d8d6ce"
                  metalness={1}
                  roughness={0.2}
                />
              </mesh>
            ))}
            <mesh position={[0, 0, z > 0 ? 0.16 : -0.16]}>
              <circleGeometry args={[0.1, 20]} />
              <meshStandardMaterial color="#9e7d38" side={THREE.DoubleSide} />
            </mesh>
          </group>
        )),
      )}
      {[-0.72, 0.72].map((z) => (
        <group key={z}>
          <RoundedBox
            args={[0.12, 0.12, 0.34]}
            radius={0.03}
            position={[2.19, 0.77, z]}
          >
            <meshStandardMaterial
              color="#fff9dc"
              emissive="#fff1c4"
              emissiveIntensity={1.8}
            />
          </RoundedBox>
          <RoundedBox
            args={[0.1, 0.08, 0.35]}
            radius={0.02}
            position={[-2.25, 0.78, z]}
          >
            <meshStandardMaterial
              color="#883f31"
              emissive="#883f31"
              emissiveIntensity={0.4}
            />
          </RoundedBox>
          <mesh position={[-0.1, 0.88, z * 1.24]}>
            <boxGeometry args={[0.25, 0.035, 0.025]} />
            <meshStandardMaterial color="#b39a65" metalness={1} />
          </mesh>
          <mesh position={[0.65, 1.18, z * 1.23]}>
            <boxGeometry args={[0.2, 0.08, 0.16]} />
            <meshStandardMaterial color="#dccda7" metalness={1} />
          </mesh>
        </group>
      ))}
      {[-0.75, 0.75].map((z) => (
        <group key={"trim" + z}>
          <mesh position={[-0.15, 1.34, z]}>
            <boxGeometry args={[0.07, 0.66, 0.04]} />
            <meshStandardMaterial
              color="#d8c6a2"
              metalness={0.6}
              roughness={0.25}
            />
          </mesh>
          <mesh position={[-0.15, 0.7, z * 1.18]}>
            <boxGeometry args={[0.012, 0.37, 0.013]} />
            <meshStandardMaterial color="#a39170" />
          </mesh>
          <mesh position={[0.2, 0.4, z * 1.2]}>
            <boxGeometry args={[2.3, 0.045, 0.025]} />
            <meshStandardMaterial color="#8c7b5b" metalness={0.6} />
          </mesh>
        </group>
      ))}
      <mesh position={[2.28, 0.55, 0]}>
        <boxGeometry args={[0.04, 0.22, 0.9]} />
        <meshStandardMaterial color="#303333" />
      </mesh>
      {Array.from({ length: 9 }, (_, i) => (
        <mesh key={i} position={[2.31, 0.55, (i - 4) * 0.09]}>
          <boxGeometry args={[0.02, 0.18, 0.012]} />
          <meshStandardMaterial color="#c9bb96" metalness={1} />
        </mesh>
      ))}
      <group ref={shield} position={[-1.6, 2.25, 0.3]} scale={0.62}>
        <Profile
          depth={0.1}
          color="#bd9236"
          points={[
            [-0.58, 0.7],
            [0, 0.9],
            [0.58, 0.7],
            [0.52, -0.1],
            [0, -0.65],
            [-0.52, -0.1],
          ]}
        />
        <Profile
          depth={0.12}
          color="#eee5cb"
          position={[0, 0, 0.1]}
          points={[
            [-0.43, 0.58],
            [0, 0.72],
            [0.43, 0.58],
            [0.38, -0.05],
            [0, -0.45],
            [-0.38, -0.05],
          ]}
          glass
        />
        <mesh position={[0, 0.2, 0.28]} rotation={[0, 0, -0.65]}>
          <boxGeometry args={[0.08, 0.46, 0.06]} />
          <meshStandardMaterial color="#a47c28" />
        </mesh>
      </group>
      {scanning && (
        <mesh ref={scan} position={[0, 1, 0]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[2.3, 2]} />
          <meshBasicMaterial
            color="#dbb44f"
            transparent
            opacity={0.18}
            side={THREE.DoubleSide}
            depthWrite={false}
          />
        </mesh>
      )}
      <mesh position={[1.4, 1.25, 1]} onClick={onInfo}>
        <sphereGeometry args={[0.06, 12, 12]} />
        <meshBasicMaterial color="#f7d975" />
      </mesh>
    </group>
  );
}
export default function Vehicle({
  active = true,
  reduced = false,
  scanning = false,
  onInfo = () => {},
}: {
  active?: boolean;
  reduced?: boolean;
  scanning?: boolean;
  onInfo?: () => void;
}) {
  return (
    <Canvas
      shadows
      dpr={[1, 1.5]}
      frameloop={active && !reduced ? "always" : "demand"}
      camera={{ position: [5, 3.1, 6], fov: 38 }}
      gl={{ antialias: true, alpha: true }}
      aria-label="Interactive three dimensional automobile"
    >
      <ambientLight intensity={0.65} />
      <directionalLight
        position={[4, 7, 5]}
        intensity={3}
        castShadow
        shadow-mapSize={[1024, 1024]}
      />
      <Environment resolution={64}>
        <Lightformer
          position={[0, 5, 0]}
          rotation={[Math.PI / 2, 0, 0]}
          scale={[8, 5, 1]}
          intensity={3}
        />
        <Lightformer position={[-4, 2, -3]} scale={[5, 3, 1]} intensity={2} />
      </Environment>
      <Car scanning={scanning} reduced={reduced} onInfo={onInfo} />
      <ContactShadows
        position={[0, -0.04, 0]}
        opacity={0.25}
        scale={12}
        blur={2.5}
        far={5}
        frames={1}
      />
      <OrbitControls
        enablePan={false}
        minDistance={5}
        maxDistance={10}
        minPolarAngle={0.7}
        maxPolarAngle={1.5}
        autoRotate={active && !reduced}
        autoRotateSpeed={0.3}
        target={[0, 0.9, 0]}
      />
    </Canvas>
  );
}
