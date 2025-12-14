public class MultiD_Array {
    public static void main(String args[]) {
        int[][][][][][][][][][][][] MultiD = new int[2][3][2][2][3][2][4][4][3][2][4][4];
        int counter = 1;

        for (int i = 0; i < MultiD.length; i++) {
            for (int j = 0; j < MultiD[i].length; j++) {
                for (int k = 0; k < MultiD[i][j].length; k++) {
                    for (int l = 0; l < MultiD[i][j][k].length; l++) {
                        for (int m = 0; m < MultiD[i][j][k][l].length; m++) {
                            for (int n = 0; n < MultiD[i][j][k][l][m].length; n++) {
                                for (int o = 0; o < MultiD[i][j][k][l][m][n].length; o++) {
                                    for (int p = 0; p < MultiD[i][j][k][l][m][n][o].length; p++) {
                                        for (int q = 0; q < MultiD[i][j][k][l][m][n][o][p].length; q++) {
                                            for (int r = 0; r < MultiD[i][j][k][l][m][n][o][p][q].length; r++) {
                                                for (int s = 0; s < MultiD[i][j][k][l][m][n][o][p][q][r].length; s++) {
                                                    for (int t = 0; t < MultiD[i][j][k][l][m][n][o][p][q][r][s].length; t++) {
                                                        MultiD[i][j][k][l][m][n][o][p][q][r][s][t] = counter;
                                                        counter++;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        for (int i = 0; i < MultiD.length; i++) {
            for (int j = 0; j < MultiD[i].length; j++) {
                for (int k = 0; k < MultiD[i][j].length; k++) {
                    for (int l = 0; l < MultiD[i][j][k].length; l++) {
                        for (int m = 0; m < MultiD[i][j][k][l].length; m++) {
                            for (int n = 0; n < MultiD[i][j][k][l][m].length; n++) {
                                for (int o = 0; o < MultiD[i][j][k][l][m][n].length; o++) {
                                    for (int p = 0; p < MultiD[i][j][k][l][m][n][o].length; p++) {
                                        for (int q = 0; q < MultiD[i][j][k][l][m][n][o][p].length; q++) {
                                            for (int r = 0; r < MultiD[i][j][k][l][m][n][o][p][q].length; r++) {
                                                for (int s = 0; s < MultiD[i][j][k][l][m][n][o][p][q][r].length; s++) {
                                                    for (int t = 0; t < MultiD[i][j][k][l][m][n][o][p][q][r][s].length; t++) {
                                                        System.out.println("Coordinates: [" + i + j + k + l + m + o + p + q + r + s + t + "] == " + MultiD[i][j][k][l][m][n][o][p][q][r][s][t]);
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
