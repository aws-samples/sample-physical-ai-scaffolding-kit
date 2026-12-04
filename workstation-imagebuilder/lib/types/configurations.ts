export type ImageConfig = {
  readonly baseImage: string;
  /**
   * Instance type that runs the build, or a list of candidates. Image Builder
   * tries them in order, so a list lets a build survive one type being out of
   * capacity. The resulting AMI does not depend on which candidate ran it, so
   * order the list by cost and put last resorts at the end.
   *
   * For a GPU image every candidate needs a GPU the driver component supports
   * (Turing or newer for the open kernel module), because the build runs
   * nvidia-smi, and at least 32 GiB of RAM for the Isaac Sim install and its
   * headless startup check.
   */
  readonly buildInstanceType: string | readonly string[];
  readonly diskSizeGb: number;
  readonly parameters?: Record<string, Record<string, string>>;
};

export type Configuration = {
  VpcId: string;
  DefaultInstanceType: string;
  ImageNames: string[];
  /** IPv4 CIDR ranges allowed to connect to Amazon DCV (TCP/UDP 8443). */
  AllowedIpv4Cidrs: string[];
};
