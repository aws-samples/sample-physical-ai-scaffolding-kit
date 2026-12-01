export type ImageConfig = {
  readonly baseImage: string;
  /**
   * Instance type that runs the build, or a list of candidates. Image Builder
   * tries them in order, so a list lets a build survive one type being out of
   * capacity. Every candidate must have a GPU the driver component supports,
   * because the build verifies it with nvidia-smi. The resulting AMI does not
   * depend on which candidate ran it.
   */
  readonly buildInstanceType: string | readonly string[];
  readonly diskSizeGb: number;
  readonly parameters?: Record<string, Record<string, string>>;
};

export type Configuration = {
  VpcId: string;
  DefaultInstanceType: string;
  ImageNames: string[];
};
