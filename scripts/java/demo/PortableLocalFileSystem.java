package demo;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.BasicFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.ArrayList;
import org.apache.hadoop.fs.FileStatus;
import org.apache.hadoop.fs.LocalFileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.fs.RawLocalFileSystem;
import org.apache.hadoop.fs.permission.FsPermission;

/** File system local cho demo Windows. Không đổi ACL; dùng ACL kế thừa của thư mục.
 * Spark/Hadoop vẫn đọc, ghi, tính và commit Parquet thật. Không cần binary winutils lạ.
 * Không dùng adapter này cho HDFS, cluster, hoặc môi trường cần POSIX permissions.
 */
public class PortableLocalFileSystem extends LocalFileSystem {
    public PortableLocalFileSystem() { super(new PortableRaw()); }
    public static class PortableRaw extends RawLocalFileSystem {
        @Override public void setPermission(Path p, FsPermission permission) throws IOException {
            java.nio.file.Path nio = pathToFile(p).toPath();
            if (!Files.exists(nio)) throw new java.io.FileNotFoundException(p.toString());
            // Windows ACL giữ nguyên, không mô phỏng chmod hay gọi shell.
        }
        @Override public boolean mkdirs(Path p, FsPermission permission) throws IOException {
            Files.createDirectories(pathToFile(p).toPath());
            return true;
        }
        @Override public FileStatus getFileStatus(Path p) throws IOException {
            java.nio.file.Path nio=pathToFile(p).toPath();
            if (!Files.exists(nio)) throw new java.io.FileNotFoundException(p.toString());
            BasicFileAttributes a=Files.readAttributes(nio,BasicFileAttributes.class);
            return new FileStatus(a.size(),a.isDirectory(),1,getDefaultBlockSize(p),
                a.lastModifiedTime().toMillis(),a.lastAccessTime().toMillis(),
                FsPermission.getDefault(),"","",p.makeQualified(getUri(),getWorkingDirectory()));
        }
        @Override public FileStatus[] listStatus(Path p) throws IOException {
            java.nio.file.Path nio=pathToFile(p).toPath();
            if (!Files.isDirectory(nio)) return new FileStatus[]{getFileStatus(p)};
            ArrayList<FileStatus> entries=new ArrayList<>();
            try (java.nio.file.DirectoryStream<java.nio.file.Path> stream=Files.newDirectoryStream(nio)) {
                for(java.nio.file.Path child:stream) entries.add(getFileStatus(new Path(child.toUri())));
            }
            return entries.toArray(new FileStatus[0]);
        }
    }
}
