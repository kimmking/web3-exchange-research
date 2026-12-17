/* 后量子算法微基准：密钥生成 / 封装解封装 / 签名验签（OpenSSL 3.5 EVP API）
   编译：clang -O2 -I/usr/local/opt/openssl@3/include -L/usr/local/opt/openssl@3/lib -lcrypto -Wl,-rpath,/usr/local/opt/openssl@3/lib _build/bench_pqc.c -o /tmp/bench_pqc
   注意：用 EVP 公开接口；ML-KEM 走 encapsulate/decapsulate，ML-DSA/SLH-DSA 走 DigestSign/DigestVerify。 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <openssl/evp.h>
#include <openssl/err.h>

static double now(void){ struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec/1e9; }

static EVP_PKEY *keygen(const char *alg, double *sec){
    EVP_PKEY_CTX *kctx = EVP_PKEY_CTX_new_from_name(NULL, alg, NULL);
    if(!kctx){ fprintf(stderr,"no ctx %s\n",alg); exit(1); }
    if(EVP_PKEY_keygen_init(kctx) <= 0){ fprintf(stderr,"init fail %s\n",alg); exit(1); }
    EVP_PKEY *pkey = NULL; double t0 = now();
    if(EVP_PKEY_generate(kctx, &pkey) <= 0){ fprintf(stderr,"gen fail %s\n",alg); exit(1); }
    *sec = now() - t0; EVP_PKEY_CTX_free(kctx); return pkey;
}

static void bench_kem(const char *alg, int n){
    EVP_PKEY *pkey = NULL; double sec;
    pkey = keygen(alg, &sec);
    (void)sec;
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_from_pkey(NULL, pkey, NULL);
    if(EVP_PKEY_encapsulate_init(ctx, NULL) <= 0){ fprintf(stderr,"encap init fail %s\n",alg); exit(1); }
    size_t ctlen = 0, slen = 0;
    EVP_PKEY_encapsulate(ctx, NULL, &ctlen, NULL, &slen);
    unsigned char *ct = malloc(ctlen), *sec1 = malloc(slen), *sec2 = malloc(slen);
    double t0 = now();
    for(int i=0;i<n;i++){ size_t cl = ctlen, sl = slen;
        if(EVP_PKEY_encapsulate(ctx, ct, &cl, sec1, &sl) <= 0){ fprintf(stderr,"encap fail %s\n",alg); ERR_print_errors_fp(stderr); exit(1); } }
    double enc = (now()-t0) / n;
    EVP_PKEY_CTX_free(ctx);
    /* 每次封装后用对应私钥解封，循环内只计解封 */
    ctx = EVP_PKEY_CTX_new_from_pkey(NULL, pkey, NULL);
    if(EVP_PKEY_decapsulate_init(ctx, NULL) <= 0){ fprintf(stderr,"decap init fail %s\n",alg); exit(1); }
    /* 预生成 n 组密文会占内存，改为小批量：解封同一批密文循环（值只与运算耗时有关） */
    t0 = now();
    for(int i=0;i<n;i++){ size_t sl = slen; if(EVP_PKEY_decapsulate(ctx, sec2, &sl, ct, ctlen) <= 0){ fprintf(stderr,"decap fail %s\n",alg); exit(1);} }
    double dec = (now()-t0) / n;
    /* keygen 稳定态：再生成若干次取平均 */
    double ksum = 0; int kn = n > 30 ? 30 : n;
    for(int i=0;i<kn;i++){ EVP_PKEY *p2 = keygen(alg, &sec); ksum += sec; EVP_PKEY_free(p2); }
    printf("%s,keygen,%.1f\n", alg, kn / ksum);
    printf("%s,encap,%.1f\n", alg, 1/enc);
    printf("%s,decap,%.1f\n", alg, 1/dec);
    printf("%s,sizes,%zu,%zu,%zu\n", alg, ctlen, slen, (size_t)EVP_PKEY_get_size(pkey));
    free(ct); free(sec1); free(sec2); EVP_PKEY_free(pkey); EVP_PKEY_CTX_free(ctx);
}

static void bench_sig(const char *alg, int n){
    EVP_PKEY *pkey = NULL; double sec;
    pkey = keygen(alg, &sec);
    unsigned char msg[128]; for(int i=0;i<128;i++) msg[i] = i;
    unsigned char sig[40000]; size_t siglen = 0;
    double t0 = now();
    for(int i=0;i<n;i++){
        EVP_MD_CTX *m = EVP_MD_CTX_new(); EVP_PKEY_CTX *pc = NULL;
        if(!EVP_DigestSignInit_ex(m, &pc, NULL, NULL, NULL, pkey, NULL)){ fprintf(stderr,"sign init fail %s\n",alg); exit(1); }
        size_t sl = sizeof sig;
        if(!EVP_DigestSign(m, sig, &sl, msg, sizeof msg)){ fprintf(stderr,"sign fail %s\n",alg); ERR_print_errors_fp(stderr); exit(1); }
        siglen = sl; EVP_MD_CTX_free(m);
    }
    double sg = (now()-t0)/n;
    t0 = now();
    for(int i=0;i<n;i++){
        EVP_MD_CTX *m = EVP_MD_CTX_new(); EVP_PKEY_CTX *pc = NULL;
        if(!EVP_DigestVerifyInit_ex(m, &pc, NULL, NULL, NULL, pkey, NULL)){ fprintf(stderr,"verify init fail %s\n",alg); exit(1); }
        if(EVP_DigestVerify(m, sig, siglen, msg, sizeof msg) != 1){ fprintf(stderr,"verify fail %s\n",alg); ERR_print_errors_fp(stderr); exit(1); }
        EVP_MD_CTX_free(m);
    }
    double vf = (now()-t0)/n;
    double ksum = 0; int kn = (strstr(alg,"SLH") ? (n>5?5:n) : (n>50?50:n));
    for(int i=0;i<kn;i++){ EVP_PKEY *p2 = keygen(alg, &sec); ksum += sec; EVP_PKEY_free(p2); }
    printf("%s,keygen,%.1f\n", alg, kn/ksum);
    printf("%s,sign,%.1f\n", alg, 1/sg);
    printf("%s,verify,%.1f\n", alg, 1/vf);
    printf("%s,sizes,%zu,%zu,%zu\n", alg, siglen, (size_t)EVP_PKEY_get_size(pkey), 0UL);
    EVP_PKEY_free(pkey);
}

int main(void){
    int n = 2000;
    const char *kems[] = {"ML-KEM-512","ML-KEM-768","ML-KEM-1024"};
    for(int i=0;i<3;i++) bench_kem(kems[i], n*5);
    const char *sigs[] = {"ML-DSA-44","ML-DSA-65","ML-DSA-87"};
    for(int i=0;i<3;i++) bench_sig(sigs[i], n);
    bench_sig("SLH-DSA-SHA2-128s", 3);
    bench_sig("SLH-DSA-SHA2-128f", 30);
    bench_sig("SLH-DSA-SHA2-256s", 2);
    return 0;
}
